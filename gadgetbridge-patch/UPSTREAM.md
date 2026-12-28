# یادداشت فورک

## نسخه پایه

کامیت `a0948ee1cbc2a870f91d313f8e37df5f524465f7` از Gadgetbridge
(کلون‌شده ۲۵ دسامبر ۲۰۲۶، `--depth 1`). مجوز GPLv3 می‌ماند.

## ساخت

```sh
./gradlew assembleMainlineDebug     # یا باز کردن در Android Studio
```

APK ساخته شده است: JDK 17 و Android SDK 34 (AGP 8.6.1، Gradle 8.10.2)،
`debug`، `targetSdk 34`، `minSdk 21`. روی گوشی نصب و اجرا شد (نسخه ۱).

## اصلاح ساخت (از upstream نیست)

کامیت پایه به `com.github.Freeyourgadget:greendao:1998d7c...` از JitPack
وابسته است و JitPack دیگر آن را نمی‌سازد (روی `android-23` شکست می‌خورد).
کلاس‌های DAO ساخته‌شده در درخت نیستند، پس ساخت نمی‌توانست مولد را اجرا کند.
اصلاح: مولد (`GBDaoGenerator/src/de/`) و قالب‌ها
(`GBDaoGenerator/src-template/`) از شاخه master گجت‌بریج برداشته شدند و
`GBDaoGenerator/build.gradle` فقط `org.freemarker:freemarker:2.3.35` و
پوشه منابع را می‌خواهد. هیچ فایل ساخت دیگری عوض نشد.

## فایل‌های عوض‌شده (patch در `patches/`)

| فایل | تغییر |
|---|---|
| `service/devices/huami/HuamiSupport.java` | `persianForBand()` اضافه شد؛ متن اعلان و دو مسیر متن تماس را می‌پیچد |
| `externalevents/PhoneCallReceiver.java` | وقتی `PersianPrefs.ANSWER_ON_MUTE` روشن است، رویداد بی‌صدا تماس را در یک thread جدا پاسخ می‌دهد |
| `GBDaoGenerator/build.gradle` + `src/de`، `src-template` | وابستگی مرده JitPack برداشته شد |
| `app/src/main/AndroidManifest.xml` | سرویس دسترس‌پذیری اعلان شد |

## فایل‌های نو

| فایل | کار |
|---|---|
| `util/persian/PersianText.java` | شکل‌دهی، شکستن خط، ترتیب دیداری (جاوا ساده، تست‌شده) |
| `util/persian/PersianGlyphMap.java` | جدول کدپوینت هر دو نسخه فونت |
| `util/persian/PersianPrefs.java` | سه کلید؛ عوض کن و دوباره بساز |
| `externalevents/CallAnswerController.java` | **تنها جایی که برای یک گوشی خاص عوض می‌شود** |
| `externalevents/CallAnswerAccessibilityService.java` | وقتی دو راه اول کار نکرد، دکمه پاسخ را کلیک می‌کند |
| `res/xml/call_answer_accessibility.xml` | تنظیم سرویس دسترس‌پذیری |

## چرا این نقطه‌ها

`HuamiSupport.onNotification()` همه متن اعلان Mi Band 4 را از
`getNotificationBody()` می‌سازد، و `onSetCallState()` / `onSetCallStateNew()`
اسم تماس‌گیرنده را از `NotificationUtils.getPreferredTextFor(callSpec)`.
این‌ها تنها جاهایی هستند که متن بند ساخته می‌شود، پس فیلتر فارسی همان‌جاست.

دکمه بی‌صدا به‌صورت broadcast `MUTE_CALL` از
`AbstractDeviceSupport.handleGBDeviceEvent(GBDeviceEventCallControl)` می‌رسد.
همان‌جا «بی‌صدا» به «پاسخ» تبدیل می‌شود.

**آزمون ۲۵ دسامبر ۲۰۲۶:** روی Mi Band 4 استاندارد (بدون NFC) دکمه بی‌صدا
رویداد `0x09` (`CALL_IGNORE`) می‌فرستد و دکمه سرخ `0x07` (`CALL_REJECT`،
تماس را قطع می‌کند). هر دو در `HuamiSupport.handleDeviceEvent()` رمزگشایی
می‌شوند. جزئیات: `../docs/fa/measure-mute-event.md`.
