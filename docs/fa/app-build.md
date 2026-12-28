# ساخت و نصب اپ گوشی (Poco X7 Pro، HyperOS، اندروید ۱۷)

این فورک Gadgetbridge است. کارهای اضافه‌شده:

۱. متن اعلان فارسی را قبل از فرستادن به بند، شکل‌دهی و برعکس می‌کند.
۲. دکمه «بی‌صدا» روی صفحه تماس بند، تماس را **پاسخ** می‌دهد.

## فایل آماده

APK در بخش Releases همین مخزن است: `app-mainline-debug.apk`.
Gadgetbridge `0.83.0` (versionCode 235)، variant `mainline`، نوع `debug`،
با امضای دیباگ. SHA-256: `302975fcda243a8cd35904d0a74adc59db63dcac8613c0fb11475cc3203b2901`

**تغییر نسخه ۳:** در نسخه ۲ لاگ نشان داد تماس زنگ‌زن «در حال تماس» دیده می‌شد،
پس هیچ مرحله‌ای اجرا نمی‌شد. علت: `TelecomManager.isInCall()` و
`AudioManager.MODE_IN_CALL` هنگام زنگ‌زدن هم true هستند. حالا «تماس فعال» فقط با
`TelephonyManager` حالت `OFFHOOK` سنجیده می‌شود. حالت خام هر سه منبع هم لاگ می‌شود.
امضای دیباگ همان قبلی است، پس روی نسخه قبلی نصب می‌شود و لازم نیست اپ را پاک کنی.

**نسخه ۱ روی گوشی نصب شد و دکمه بی‌صدا آزمون شد.** نسخه ۳ فقط کامپایل و
بسته‌بندی شده است.

## ۱. ساخت (اگر خودت می‌خواهی بسازی)

```sh
git clone https://github.com/Freeyourgadget/Gadgetbridge.git gb
cd gb && git checkout a0948ee1cbc2a870f91d313f8e37df5f524465f7
cp -r /path/to/miband4-persian-calls/gadgetbridge-patch/new-files/. .
git apply /path/to/miband4-persian-calls/gadgetbridge-patch/patches/*.patch
./gradlew assembleMainlineDebug
```

ساخت آفلاین کار می‌کند: مولد greenDAO داخل مخزن گذاشته شده است و
دیگر به JitPack وصل نمی‌شود (`GBDaoGenerator/build.gradle`).

یا در Android Studio: پوشه را باز کن، صبر کن تا Gradle تمام شود، بعد
`Build → Build APK(s)`.

خروجی: `app/build/outputs/apk/mainline/debug/app-mainline-debug.apk`

## ۲. سه تنظیم مهم

فایل `app/src/main/java/nodomain/freeyourgadget/gadgetbridge/util/persian/PersianPrefs.java`:

| مقدار | پیش‌فرض | معنی |
|---|---|---|
| `RTL_ENABLED` | true | شکل‌دهی و راست‌به‌چپ روشن |
| `FONT_VARIANT` | FORMS | باید با فونتی که نصب کردی یکی باشد |
| `ANSWER_ON_MUTE` | true | دکمه بی‌صدا = پاسخ (وقتی true) |

**برای اندازه‌گیری رفتار بند، `ANSWER_ON_MUTE = false` بگذار.** آن‌وقت اپ مثل
Gadgetbridge رسمی است و می‌توانی ببینی دکمه بی‌صدا پیام می‌فرستد یا نه
(`measure-mute-event.md`).

## ۳. نصب APK روی Poco X7 Pro

فایل APK را با کابل به گوشی بریز و باز کن. HyperOS ممکن است بگوید
«نصب از این منبع مجاز نیست»: `Settings → Apps → ... → Install unknown apps`
برای همان برنامه (فایل‌منیجر یا Chrome) اجازه بده.

## ۴. مجوزهایی که باید بدهی (به ترتیب)

این‌ها را HyperOS پنهان می‌کند، پس مسیر دقیق را بنویس:

۱. **Phone و Answer phone calls**
   `Settings → Apps → Manage apps → Gadgetbridge → Permissions`
   هر دو را Allow کن. اگر «Answer phone calls» جدا نیست، در همان صفحه
   `Phone` را بده؛ اندروید هر دو را با هم می‌دهد.
   یا ساده‌تر: در Gadgetbridge، `Settings → Permissions` را باز کن و
   همه را Allow کن.

۲. **اجازه نصب کنار Play (restricted settings)** — لازم است، وگرنه
   سرویس دسترس‌پذیری روشن نمی‌شود. این APK از بیرون Play نصب می‌شود و
   اندروید ۱۳ به بعد دسترس‌پذیری را برای چنین اپی می‌بندد.
   - اول یک بار سعی کن سرویس را روشن کنی تا پیام «Restricted setting»
     را ببینی.
   - بعد: `Settings → Apps → Manage apps → Gadgetbridge`، منوی سه‌نقطه
     بالا سمت راست → **Allow restricted settings**.
   (این گزینه فقط بعد از آن پیام ظاهر می‌شود.)

۳. **سرویس دسترس‌پذیری**
   `Settings → Accessibility → Downloaded apps → Gadgetbridge call answer → On`
   HyperOS ممکن است هشدار بدهد؛ قبول کن. این سرویس فقط وقتی کاری می‌کند
   که بند درخواست پاسخ بدهد.

۴. **Autostart**
   `Settings → Apps → Background autostart → Gadgetbridge → On`
   (در بعضی نسخه‌ها: `Settings → Apps → Manage apps → Gadgetbridge → Autostart`.)
   بدون این، HyperOS اپ را می‌بندد و سرویس دسترس‌پذیری هم خاموش می‌شود.

۵. **باتری بدون محدودیت**
   `Settings → Apps → Manage apps → Gadgetbridge → Battery → No restrictions`
   و اگر بود: `Settings → Battery → App battery saver → Gadgetbridge → No restrictions`.

۶. **قفل اپ در لیست اپ‌های اخیر**
   در Recents، کارت Gadgetbridge را نگه دار و قفل را بزن.

۷. در همان صفحه اپ، **Pause app activity if unused** را خاموش کن.

## ۵. کدام راه پاسخ دادن روی این گوشی امتحان می‌شود

اندروید راه استاندارد برای اپ جانبی ندارد. گوگل می‌گوید اپ باید «اپ تلفن
پیش‌فرض» شود؛ برای این کار زیادی است. پس سه راه پشت سر هم امتحان می‌شود
و هر راه با **وضعیت واقعی تماس** سنجیده می‌شود، چون HyperOS بعضی
درخواست‌ها را بی‌خطا نادیده می‌گیرد:

۱. `TelecomManager.acceptRingingCall()` — با مجوز Answer phone calls.
   این متد از اندروید ۱۰ منسوخ است ولی هنوز کار می‌کند؛ HyperOS گاهی
   بی‌صدا رد می‌کند، برای همین بعد از ۱٫۵ ثانیه وضعیت تماس چک می‌شود.
۲. `KEYCODE_HEADSETHOOK` — مثل دکمه هندزفری. برای واتساپ، تلگرام، سیگنال
   و معمولاً اپ تلفن.
۳. کلیک روی دکمه پاسخ با سرویس دسترس‌پذیری — روی اپ تلفن گوگل و صفحه
   تماس شیائومی کار می‌کند. هیچ Activity از پس‌زمینه باز نمی‌کند، چون
   HyperOS آن را می‌بندد.

هر سه در یک فایل هستند:
`app/src/main/java/.../externalevents/CallAnswerController.java`

اگر روی گوشی تو کار نکرد، فقط همین فایل را عوض کن. کلمه‌ها و شناسه‌های
دکمه پاسخ (فارسی و انگلیسی، گوگل و شیائومی) در
`CallAnswerAccessibilityService.java` است. دکمه‌های «رد» و «پایان» عمداً
کلیک نمی‌شوند.

**مهم:** دکمه «رد تماس» بند دست‌نخورده است. عیب این طرح این است که با
`ANSWER_ON_MUTE = true`، دکمه «بی‌صدا» دیگر تماس را ساکت نمی‌کند.

## ۶. اگر پاسخ نداد

لاگ را با کابل بگیر:

```
adb logcat -s Gadgetbridge:V | grep -i -E "answer|mute|CALL_CONTROL"
```

در لاگ این خط‌ها را ببین:

| خط | معنی |
|---|---|
| `ANSWER: mute button pressed while ringing` | دکمه بی‌صدا رسید و پاسخ شروع شد |
| `ANSWER: raw state before any step: telephony=..., audioMode=..., telecom.isInCall=...` | حالت خام اندروید قبل از تلاش: idle / ringing / offhook |
| `ANSWER: step 1/3 = TelecomManager...` | راه اول (`acceptRingingCall`) اجرا شد |
| `ANSWER: step 1/3 did not answer` | راه اول کار نکرد، راه بعدی |
| `ANSWER: step 2/3 = KEYCODE_HEADSETHOOK` | راه دوم (کلید هدست) اجرا شد |
| `ANSWER: step 3/3 = accessibility click...` | راه سوم (کلیک روی دکمه پاسخ) اجرا شد |
| `ANSWER: the call is active already, nothing to answer` | تماس از قبل پاسخ داده شده بود |
| `ANSWER: the call state changed to in a call` | تماس پاسخ داده شد |
| `ANSWER: every step failed` | هر سه راه شکست خورد |
| `Accessibility service is off` | سرویس دسترس‌پذیری خاموش شده |

اگر `Accessibility service is off` دیدی، مرحله ۴-۳ و ۴-۴ بالا را دوباره
انجام بده. HyperOS بعد از بستن اپ، سرویس را خاموش می‌کند.
