import base64
import hashlib
import json
import re
from datetime import timezone as utc_timezone
from pathlib import Path
from uuid import uuid4

from cryptography.fernet import Fernet, MultiFernet
from django.conf import settings
from django.core import signing
from django.db import transaction
from django.utils import timezone
from django.utils.html import escape
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from .models import TeacherAgreement, TeachingProfile
from .views import AcademyView, my_teacher

VERSION = "v3"
TEMPLATE = json.loads((Path(__file__).parent / "agreement" / "v3.json").read_text())
RATES = {20: (75, 80), 25: (95, 100), 30: (110, 120)}
REVIEW_SALT = "recitera.teacher-agreement.v3"
DOCUMENT_SALT = "recitera.teacher-agreement.v2"
SECTION_KEYS = tuple(TEMPLATE["acknowledgments"])[:6]
FINAL_KEYS = ("chkEssentialObligations", "chkFinalBind")


def document_cipher():
    keys = [settings.SECRET_KEY, *settings.SECRET_KEY_FALLBACKS]
    return MultiFernet([
        Fernet(base64.urlsafe_b64encode(hashlib.sha256((DOCUMENT_SALT + ":" + key).encode()).digest()))
        for key in keys
    ])


def agreement_receipt(agreement):
    return {
        "reference": str(agreement.reference),
        "version": agreement.version,
        "signed_at": agreement.signed_at.isoformat(),
        "rate": agreement.rate,
    }


def signed_agreement(agreement, document=None):
    if document is None:
        document = document_cipher().decrypt(agreement.document_ciphertext.encode()).decode()
    return {"status": "signed", "receipt": agreement_receipt(agreement), "document": document}


def render_document(details, rate, effective_date, *, only_section=None, reference=None, signed_at=None, confirmations=()):
    discount, regular = RATES[rate]
    signature = "Pending Electronic Signature & Schedule Confirmations"
    if reference and signed_at:
        stamp = signed_at.astimezone(utc_timezone.utc).isoformat()
        signature = f"Electronically signed by {details['fullName']} · Timestamp (UTC): {stamp} · Verification ID: {reference} · Sections confirmed: 7 / 7"
    values = {
        **details,
        "effectiveDate": effective_date,
        "basePrice": rate,
        "pkgDiscountPrice": discount,
        "pkgRegularPrice": regular,
        "collaboratorSigStatus": signature,
    }
    sections = [
        re.sub(r"\{\{(\w+)\}\}", lambda match: escape(values[match[1]]), section)
        for section in TEMPLATE["sections"]
    ]
    if only_section is None:
        content = "".join(f'<section id="section-{i}">{section}</section>' for i, section in enumerate(sections))
        links = " · ".join(f'<a href="#section-{i}">{name}</a>' for i, name in enumerate(["Agreement", "Schedule A", "Schedule B", "Schedule C", "Schedule D"]))
        navigation = f'<nav aria-label="Agreement sections">{links}</nav>'
    else:
        content = f"<section>{sections[only_section]}</section>"
        navigation = ""
    if reference:
        timestamps = (*confirmations, stamp, stamp)
        acknowledgments = "".join(
            f"<li><strong>{escape(TEMPLATE['titles'][key])}</strong> — {escape(at)} (UTC)<br>{escape(' '.join(parts))}</li>"
            for (key, parts), at in zip(TEMPLATE["acknowledgments"].items(), timestamps, strict=True)
        )
        content += f"<section><h2>Section confirmations (UTC)</h2><ul>{acknowledgments}</ul></section>"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>Recitera Collaboration Agreement</title>
<style>
body{{margin:0 auto;padding:1rem;max-width:54rem;font:16px/1.6 system-ui,sans-serif;color:#202e27;overflow-wrap:anywhere}}
nav,.doc-header{{border-bottom:1px solid #c8d6ce;padding-bottom:1rem}}
a,h1,h2{{color:#24523e}} h1{{font-size:1.75rem}} h2{{font-size:1.25rem}}
li{{margin:.4rem 0}} table{{width:100%;border-collapse:collapse}}
td,th{{border:1px solid #c8d6ce;padding:.45rem;text-align:left}}
.role-card,.sig-grid>div{{border:1px solid #c8d6ce;border-radius:.5rem;padding:1rem;margin:1rem 0}}
.active-card{{border-color:#38624d;background:#edf5ee}}
section+section{{margin-top:3rem}} [id]{{scroll-margin-top:1rem}}
@media print{{nav{{display:none}} section+section{{break-before:page}} h2,h3{{break-after:avoid}}}}
</style></head><body>{navigation}{content}</body></html>"""


class AgreementDetails(serializers.Serializer):
    fullName = serializers.CharField(max_length=220)
    idNumber = serializers.CharField(max_length=100)
    address = serializers.CharField(max_length=500)
    email = serializers.EmailField(max_length=254)
    phone = serializers.RegexField(r"^\+[0-9][0-9 ().-]{5,38}$", max_length=40)


def review_key(profile, document):
    digest = hashlib.sha256(document.encode()).hexdigest()
    acknowledgments = hashlib.sha256(json.dumps(TEMPLATE["acknowledgments"]).encode()).hexdigest()
    return [profile.pk, profile.user_id, VERSION, digest, acknowledgments]


class MyAgreement(AcademyView):
    def get(self, request):
        profile = my_teacher(request.user)
        agreement = TeacherAgreement.objects.filter(teacher=profile).first()
        if agreement:
            return Response(signed_agreement(agreement))
        if profile.agreement_rate not in RATES:
            return Response({"status": "awaiting_rate"})
        return Response({
            "status": "pending",
            "rate": profile.agreement_rate,
            "prefill": {"fullName": request.user.get_full_name() or profile.teacher.name, "email": request.user.email},
        })

    @transaction.atomic
    def post(self, request):
        profile = TeachingProfile.objects.select_for_update().filter(user=request.user).first()
        if not profile:
            raise PermissionDenied("A teacher account is required.")
        if not isinstance(request.data, dict):
            raise ValidationError("Agreement data must be an object.")
        action = request.data.get("action")
        if action not in ("preview", "confirm", "sign"):
            raise ValidationError("Choose preview, confirm, or sign.")
        agreement = TeacherAgreement.objects.filter(teacher=profile).first()
        if agreement and action == "sign":
            return Response(signed_agreement(agreement))
        if agreement:
            raise ValidationError("This agreement is already signed.")
        rate = profile.agreement_rate
        if rate not in RATES:
            raise PermissionDenied("An administrator must assign your agreement rate.")
        serializer = AgreementDetails(data=request.data.get("details"))
        serializer.is_valid(raise_exception=True)
        details = serializer.validated_data
        now = timezone.now()
        effective_date = now.astimezone(utc_timezone.utc).strftime("%d.%m.%Y")
        document = render_document(details, rate, effective_date)
        key = review_key(profile, document)
        if action == "preview":
            return Response({
                "sections": [
                    {
                        "key": section,
                        "title": TEMPLATE["titles"][section],
                        "document": render_document(details, rate, effective_date, only_section=index - 1) if index else None,
                    }
                    for index, section in enumerate(SECTION_KEYS)
                ],
                "details": details,
                "effective_date": effective_date,
                "rate": rate,
                "review_token": signing.dumps([key, []], salt=REVIEW_SALT),
                "acknowledgments": TEMPLATE["acknowledgments"],
            })

        token = request.data.get("review_token")
        try:
            reviewed = signing.loads(token, salt=REVIEW_SALT, max_age=3600) if isinstance(token, str) else None
        except signing.BadSignature:
            reviewed = None
        if not reviewed or reviewed[0] != key:
            raise ValidationError("The agreement has changed or the review expired. Generate and review it again.")
        confirmations = reviewed[1]
        if action == "confirm":
            index = len(confirmations)
            if index >= len(SECTION_KEYS) or request.data.get("section") != SECTION_KEYS[index] or request.data.get("confirmed") is not True:
                raise ValidationError("Confirm the current section before continuing.")
            timestamp = now.astimezone(utc_timezone.utc).isoformat()
            return Response({"review_token": signing.dumps([key, [*confirmations, timestamp]], salt=REVIEW_SALT)})

        acknowledgments = request.data.get("acknowledgments")
        if len(confirmations) != len(SECTION_KEYS) or not isinstance(acknowledgments, dict) or set(acknowledgments) != set(FINAL_KEYS) or any(
            value is not True for value in acknowledgments.values()
        ):
            raise ValidationError("Confirm all sections and both final acknowledgments before signing.")
        reference = uuid4()
        signed = render_document(
            details, rate, effective_date, reference=reference, signed_at=now, confirmations=confirmations,
        )
        agreement = TeacherAgreement.objects.create(
            teacher=profile, reference=reference, version=VERSION, rate=rate, signed_at=now,
            document_ciphertext=document_cipher().encrypt(signed.encode()).decode(),
        )
        return Response(signed_agreement(agreement, signed), status=201)
