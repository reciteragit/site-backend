from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from catalog.models import Teacher
from .agreements import FINAL_KEYS, SECTION_KEYS, document_cipher
from .models import TeacherAgreement, TeachingProfile


class TeacherAgreementTests(TestCase):
    endpoint = "/api/academy/teacher/agreement/"

    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="teacher", email="teacher@example.com", first_name="Test", last_name="Teacher")
        self.student = User.objects.create_user(username="student")
        teacher = Teacher.objects.create(slug="test-teacher", name="Public Teacher", price=30)
        self.profile = TeachingProfile.objects.create(user=self.user, teacher=teacher)
        self.api = APIClient()
        self.api.force_authenticate(self.user)
        self.details = {
            "fullName": "Test <Teacher>",
            "idNumber": "TEST-123",
            "address": "123 Example Street",
            "email": self.user.email,
            "phone": "+1 555 123 4567",
        }

    def assign_rate(self, rate):
        self.profile.agreement_rate = rate
        self.profile.save(update_fields=["agreement_rate"])

    def preview(self):
        return self.api.post(self.endpoint, {"action": "preview", "details": self.details}, format="json")

    def sign(self, token, acknowledgments=None):
        return self.api.post(self.endpoint, {
            "action": "sign",
            "details": self.details,
            "review_token": token,
            "acknowledgments": acknowledgments if acknowledgments is not None else dict.fromkeys(FINAL_KEYS, True),
        }, format="json")

    def confirm(self, token, section):
        return self.api.post(self.endpoint, {
            "action": "confirm", "details": self.details, "review_token": token,
            "section": section, "confirmed": True,
        }, format="json")

    def complete_review(self, token):
        for section in SECTION_KEYS:
            result = self.confirm(token, section)
            self.assertEqual(result.status_code, 200, result.data)
            token = result.data["review_token"]
        return token

    def test_teachers_only_and_admin_rate_required(self):
        self.assertEqual(self.api.get(self.endpoint).data, {"status": "awaiting_rate"})
        self.assertEqual(self.preview().status_code, 403)
        self.assign_rate(25)
        data = self.api.get(self.endpoint).data
        self.assertEqual(data["rate"], 25)
        self.assertEqual(data["prefill"], {"fullName": "Test Teacher", "email": self.user.email})
        self.assertNotIn("agreement_status", self.api.get("/api/academy/teachers/test-teacher/").data)
        self.api.force_authenticate(self.student)
        self.assertEqual(self.api.get(self.endpoint).status_code, 403)
        self.assertEqual(self.preview().status_code, 403)

    def test_requires_exact_review_and_all_confirmations(self):
        self.assign_rate(20)
        token = self.preview().data["review_token"]
        self.assertEqual(self.sign(token).status_code, 400)
        self.assertEqual(self.confirm(token, SECTION_KEYS[1]).status_code, 400)
        token = self.complete_review(token)
        self.assertEqual(self.sign(token, {}).status_code, 400)
        self.details["address"] = "Another address"
        self.assertEqual(self.sign(token).status_code, 400)
        self.details["address"] = "123 Example Street"
        self.assign_rate(30)
        self.assertEqual(self.sign(token).status_code, 400)
        self.assertFalse(TeacherAgreement.objects.exists())

    def test_signing_is_persistent_idempotent_and_visible_in_admin(self):
        self.assign_rate(20)
        review = self.preview()
        self.assertEqual(review.status_code, 200)
        sections = review.data["sections"]
        self.assertEqual([section["key"] for section in sections], list(SECTION_KEYS))
        self.assertIn("Test &lt;Teacher&gt;", sections[1]["document"])
        for schedule, section in zip("ABCD", sections[2:], strict=True):
            self.assertIn(f"SCHEDULE {schedule}", section["document"])
        token = self.complete_review(review.data["review_token"])
        signed = self.sign(token)
        self.assertEqual(signed.status_code, 201)
        self.assertEqual(self.sign(token).data, signed.data)
        self.assertEqual(TeacherAgreement.objects.count(), 1)
        record = TeacherAgreement.objects.get()
        self.assertNotIn(self.details["idNumber"], record.document_ciphertext)
        latest = self.api.get(self.endpoint).data
        self.assertIn(self.details["idNumber"], latest["document"])
        self.assertIn(str(record.reference), latest["document"])
        self.assertIn("Sections confirmed: 7 / 7", latest["document"])
        self.assertIn("Section confirmations (UTC)", latest["document"])
        self.assertEqual(latest["receipt"]["version"], "v3")
        self.assertEqual(self.api.get("/api/academy/me/").data["teacher"]["agreement_status"], "signed")

        admin = get_user_model().objects.create_superuser(username="admin", password="local-test-password")
        self.client.force_login(admin)
        listing = self.client.get(reverse("admin:academy_teacheragreement_changelist"))
        self.assertContains(listing, "Public Teacher")
        self.assertNotContains(listing, self.details["idNumber"])
        self.assertContains(self.client.get(reverse("admin:index")), "Signed teacher agreements")

    def test_existing_v2_record_is_still_available(self):
        from django.utils import timezone
        original = "<p>Existing executed v2 agreement</p>"
        TeacherAgreement.objects.create(
            teacher=self.profile, version="v2", rate=25, signed_at=timezone.now(),
            document_ciphertext=document_cipher().encrypt(original.encode()).decode(),
        )
        result = self.api.get(self.endpoint)
        self.assertEqual(result.data["receipt"]["version"], "v2")
        self.assertEqual(result.data["document"], original)
        self.assertEqual(self.preview().status_code, 400)
