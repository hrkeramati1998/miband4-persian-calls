# تغییرهای اپ گوشی (فورک Gadgetbridge)

این پوشه همه چیزی است که برای ساختن همان APK لازم است. کد کامل Gadgetbridge
در این مخزن نیست (حجم زیاد)؛ به‌جایش patch فایل‌های عوض‌شده و فایل‌های نو
گذاشته شده تا خودت روی نسخه اصلی بگذاری.

## نسخه پایه

- پروژه: <https://github.com/Freeyourgadget/Gadgetbridge>
- کامیت پایه: `a0948ee1cbc2a870f91d313f8e37df5f524465f7`
- نسخه: Gadgetbridge `0.83.0` (versionCode 235)
- مجوز: **GPLv3** — کل اپ فورک هم زیر GPLv3 است. فایل `LICENSE` در ریشه مخزن.

## چه چیزی اضافه شد

| مورد | فایل |
|---|---|
| شکل‌دهی فارسی، راست‌به‌چپ، شکستن خط (جاوا ساده، تست‌شده) | `new-files/.../util/persian/PersianText.java` |
| جدول کدپوینت گلیف‌ها برای هر دو نسخه فونت | `new-files/.../util/persian/PersianGlyphMap.java` |
| سه کلید: `RTL_ENABLED`، `FONT_VARIANT`، `ANSWER_ON_MUTE` | `new-files/.../util/persian/PersianPrefs.java` |
| پاسخ تماس: سه راه پشت سر هم (Telecom، کلید هدست، کلیک دسترس‌پذیری) | `new-files/.../externalevents/CallAnswerController.java` |
| سرویس دسترس‌پذیری برای کلیک روی دکمه پاسخ | `new-files/.../externalevents/CallAnswerAccessibilityService.java` + `res/xml/call_answer_accessibility.xml` |
| تغییر `HuamiSupport` (متن اعلان و اسم تماس از فیلتر فارسی می‌گذرد) | `patches/HuamiSupport.java.patch` |
| تغییر `PhoneCallReceiver` (رویداد بی‌صدا = پاسخ) | `patches/PhoneCallReceiver.java.patch` |
| اعلان سرویس دسترس‌پذیری در manifest | `patches/AndroidManifest.xml.patch` |
| حذف وابستگی مرده JitPack (فقط `build.gradle`؛ دو پوشه مولد از upstream) | `new-files/GBDaoGenerator/build.gradle` |

## چطور بگذاری

```sh
git clone https://github.com/Freeyourgadget/Gadgetbridge.git gb
cd gb && git checkout a0948ee1cbc2a870f91d313f8e37df5f524465f7

# فایل‌های نو، سر جای خودشان
cp -r ../gadgetbridge-patch/new-files/. .

# فایل‌های عوض‌شده
git apply ../gadgetbridge-patch/patches/HuamiSupport.java.patch
git apply ../gadgetbridge-patch/patches/PhoneCallReceiver.java.patch
git apply ../gadgetbridge-patch/patches/AndroidManifest.xml.patch
```

patch‌ها با `-p1` و مسیر `a/app/src/main/...` نوشته شده‌اند. پوشه‌های
`GBDaoGenerator/src` و `GBDaoGenerator/src-template` فایل‌های خود upstream
هستند و اینجا تکرار نشده‌اند؛ دستور گرفتنشان بالای همان `build.gradle` نوشته شده.

## ساخت

```sh
./gradlew assembleMainlineDebug
# خروجی: app/build/outputs/apk/mainline/debug/app-mainline-debug.apk
```

این ساخت با JDK 17 و Android SDK 34 (AGP 8.6.1، Gradle 8.10.2) تست شده است.
یک اصلاح لازم است که از upstream نیست: کامیت پایه به
`com.github.Freeyourgadget:greendao` از JitPack وصل می‌شد و آن دیگر ساخته
نمی‌شود. برای همین مولد DAO و قالب‌هایش داخل درخت گذاشته شدند و
`GBDaoGenerator/build.gradle` فقط `org.freemarker:freemarker:2.3.35` را
می‌خواهد. هیچ فایل ساخت دیگری عوض نشد.

## کلیدها

`app/src/main/java/nodomain/freeyourgadget/gadgetbridge/util/persian/PersianPrefs.java`

| کلید | مقدار در APK منتشرشده | معنی |
|---|---|---|
| `RTL_ENABLED` | `true` | شکل‌دهی و راست‌به‌چپ روشن |
| `FONT_VARIANT` | `FORMS` | باید با فونتی که روی بند نصب کردی یکی باشد |
| `ANSWER_ON_MUTE` | `true` | دکمه بی‌صدا = پاسخ تماس |

برای آزمون اندازه‌گیری، `ANSWER_ON_MUTE = false` بگذار تا اپ مثل گجت‌بریج
رسمی شود. کارهای تلفن‌محور (کلمه دکمه پاسخ، مسیرهای HyperOS) در
`CallAnswerController.java` و `CallAnswerAccessibilityService.java` است.

## چه چیزی روی سخت‌افزار واقعی دیده شد

- دکمه بی‌صدا روی Mi Band 4 پیام `0x09` (`CALL_IGNORE`) می‌فرستد؛ دکمه سرخ
  `0x07` (`CALL_REJECT`). جزئیات: `../docs/fa/measure-mute-event.md`.
- APK نسخه ۱ روی گوشی نصب و آزمون شد؛ نسخه ۳ که این APK است، در تشخیص
  «تماس فعال» درست شد.
- جزئیات بیشتر: `UPSTREAM.md`.

## قید مجوز

اگر این تغییرها را پخش می‌کنی، باید کد کامل زیر GPLv3 را هم بدهی. APK در
Releases با همین شرط منتشر شده است.
