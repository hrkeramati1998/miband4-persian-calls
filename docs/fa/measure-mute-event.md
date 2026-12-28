# سنجش: آیا دکمه بی‌صدا پیام می‌فرستد؟

**جواب داده شد (۲۵ دسامبر ۲۰۲۶).** لاگ اولین تست روی Poco X7 Pro این را نشان داد:

```
characteristic changed: 00000010-0000-3512-2118-0009af100700 value: 0x09
HuamiSupport - call ignored
Got event for CALL_CONTROL
Sending intent for mute
```

- مقدار `0x09` = `HuamiDeviceEvent.CALL_IGNORE` = **دکمه بی‌صدا**. با موفقیت رسید.
- دکمه سرخ رد تماس مقدار `0x07` = `CALL_REJECT` می‌فرستد. این مسیر عوض نشده و
  هنوز تماس را قطع می‌کند (`GBCallControlReceiver` → `TelecomManager.endCall()`).
- پس `ANSWER_ON_MUTE` روی `true` گذاشته شد. فریمور دست نخورد.

بقیه این فایل توضیح آزمایش اول است و برای تاریخ نگه داشته شده.

گوشی: Poco X7 Pro، HyperOS، اندروید ۱۷.

## دو حالت ممکن

۱. **دکمه بی‌صدا فقط خود بند را ساکت می‌کند** و پیامی نمی‌فرستد.
   آن‌وقت باید دکمه دیگری پیدا کنیم یا فریمور را عوض کنیم.
۲. **دکمه بی‌صدا پیام MUTE می‌فرستد.** آن‌وقت اپ ما آن پیام را به
   «پاسخ» تبدیل می‌کند. این همان چیزی است که در فورک گذاشتیم.

## اندازه‌گیری

۱. APK فورک را بساز و نصب کن. اگر `ANSWER_ON_MUTE = false` باشد، رفتار مثل
   Gadgetbridge رسمی است. جزئیات: `app-build.md`.
۲. اپ را با بند وصل کن.
۳. در Gadgetbridge: `Settings → Logging` را باز کن. یا با کابل:

```
adb logcat -s Gadgetbridge:V
```

۴. با گوشی دوم به خودت زنگ بزن.
۵. وقتی بند زنگ می‌زند، دکمه **بی‌صدا** را بزن. بعد تماس را رد کن.
۶. در لاگ دنبال این خط‌ها بگرد:

```
Got event for CALL_CONTROL
Sending intent for mute
```

## تفسیر

| در لاگ چه دیدی | معنی |
|---|---|
| `Sending intent for mute` | پیام می‌آید. مرحله بعد: `ANSWER_ON_MUTE = true` |
| فقط `Got event for CALL_CONTROL` | پیام می‌آید ولی نوعش رد تماس است |
| هیچ خطی نبود | دکمه پیام نمی‌فرستد؛ راه فریمور لازم است |
