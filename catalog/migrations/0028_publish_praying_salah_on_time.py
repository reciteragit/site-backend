from django.db import migrations
from django.utils import timezone


BODY = """When the time for salah begins, give yourself a few minutes to make wudu, step away from what you’re doing, and pray without rushing. If you often pray near the end of the prayer window, start with one daily prayer. Check its local start time and decide in advance where you’ll pray. Once that routine feels familiar, apply it to another prayer.

The Qur’an describes prayer as an obligation with appointed times. In a hadith narrated by Abdullah ibn Mas‘ud, the Prophet Muhammad ﷺ was asked which deed is most beloved to Allah and named prayer at its appointed time. Making room for salah early in its valid window can help you give it the attention it deserves. [Qur’an 4:103](https://quran.com/4/103) · [Sahih al-Bukhari 527](https://sunnah.com/bukhari:527)

## What can you recite after Surah Al-Fatihah?

**Surah Al-Ikhlas, also known as Surah At-Tawhid, is one of several surahs you can recite after Al-Fatihah.** You can also learn other short surahs, such as Al-Kawthar, Al-Asr, Al-Falaq, and An-Nas, and recite them in the applicable rak‘ahs of an obligatory prayer. The details vary by school of Islamic law, including whether to recite a complete surah or whether selected verses are sufficient. Follow the guidance of your school or a qualified teacher. [Sahih al-Bukhari 759](https://sunnah.com/bukhari:759) · [Islamic Laws on Recitation](https://www.sistani.org/english/book/48/2233/)

## 12 short surahs to learn with Recitera

Use each video lesson to practise **correct pronunciation and recitation**. Listen to one verse at a time, pause, and repeat it aloud. Pay attention to how the letters sound, which vowels are held, and where the reciter pauses. Then practise the whole surah at a pace you can sustain in salah.

### 1. Surah Al-Ikhlas (At-Tawhid) · 112

Al-Ikhlas affirms the oneness of Allah in four verses. Listen closely to the second verse and practise saying it clearly on its own before reciting the full surah. [Find Al-Ikhlas on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Ikhlas)

### 2. Surah Quraysh · 106

Surah Quraysh calls the people of Quraysh to worship the Lord of the Ka‘bah, who provided them with food and security. Practise the opening verses slowly until their phrasing feels familiar. [Find Quraysh on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Quraysh)

### 3. Surah Al-Asr · 103

Al-Asr reflects on time and connects faith with good deeds, truth, and patience. The last verse is the longest, so give it a few extra repetitions before reciting all three verses together. [Find Al-Asr on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Al-Asr)

### 4. Surah Al-Falaq · 113

In Al-Falaq, we seek refuge in the Lord of daybreak. Listen for the repeated wording in the verses and practise keeping each ending distinct. [Find Al-Falaq on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Al-Falaq)

### 5. Surah Al-Fil · 105

Al-Fil recalls what happened to the people of the elephant. Work through the verses in order, repeating each one before moving on. [Find Al-Fil on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Al-Fil)

### 6. Surah Al-Humazah · 104

Al-Humazah warns against mocking others and trusting in accumulated wealth. In the opening verse, listen to the difference between the similar-sounding words and repeat each one carefully. [Find Al-Humazah on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Al-Humazah)

### 7. Surah Al-Kafirun · 109

Al-Kafirun expresses devotion to Allah alone. Several lines sound similar, so listen to the full sequence and practise keeping the verses in order. [Watch the Al-Kafirun lesson on YouTube](https://www.youtube.com/watch?v=BGsTdOhUaZs)

### 8. Surah Al-Kawthar · 108

Al-Kawthar speaks of Allah’s gift of abundance and calls the Prophet ﷺ to pray and sacrifice for his Lord. Its three verses make it a manageable lesson to repeat in one practice session. [Find Al-Kawthar on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Al-Kawthar)

### 9. Surah Al-Ma‘un · 107

Al-Ma‘un brings worship and everyday conduct together, drawing attention to how people treat orphans and those in need. Practise the opening and closing verses separately, then recite the surah from the beginning. [Find Al-Ma‘un on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Al-Maun)

### 10. Surah Al-Masad · 111

Al-Masad, also known as Al-Lahab, describes the fate of Abu Lahab and his wife. Listen to the verse endings and repeat them aloud before reciting the full surah. [Find Al-Masad on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=Al-Masad)

### 11. Surah An-Nas · 114

An-Nas asks Allah for protection from harmful whispers. Listen to how the opening verses end with *an-nas* and practise keeping the repeated word clear and steady. [Find An-Nas on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=An-Nas)

### 12. Surah An-Nasr · 110

An-Nasr connects Allah’s help and victory with praising Him and seeking His forgiveness. Spend extra time on the final verse and follow the reciter’s pauses as you practise. [Find An-Nasr on Recitera’s YouTube channel](https://www.youtube.com/@Recitera.official/search?query=An-Nasr)

## Start with your next prayer

Check when your next salah begins and set aside time to pray early in its window. For recitation practice, choose one surah from the list and spend five minutes listening and repeating. Keep using the surahs you already know in prayer as you build confidence with the next one. [Explore Recitera’s step-by-step Quran courses](https://www.recitera.com/courses)
"""


def publish_article(apps, schema_editor):
    post = apps.get_model("catalog", "BlogPost")
    post.objects.using(schema_editor.connection.alias).get_or_create(
        slug="pray-salah-on-time-short-surahs",
        defaults={
            "title": "How to Pray Salah on Time and Learn 12 Short Surahs",
            "excerpt": "Build a habit of praying at the start of its time and learn 12 short surahs you can practise for recitation after Al-Fatihah.",
            "body": BODY,
            "author": "Recitera",
            "language": "en",
            "seo_title": "How to Pray Salah on Time | 12 Short Surahs for Salah",
            "seo_description": "Learn how to pray salah early in its valid time, what you can recite after Al-Fatihah, and how to practise 12 short surahs with Recitera’s video lessons.",
            "published": True,
            "published_at": timezone.now(),
            "noindex": False,
        },
    )


class Migration(migrations.Migration):
    dependencies = [("catalog", "0027_blogpost")]
    operations = [migrations.RunPython(publish_article, migrations.RunPython.noop)]
