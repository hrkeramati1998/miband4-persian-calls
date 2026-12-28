# Mi Band 4 — فارسی، پاسخ تماس با دکمه بی‌صدا، آیکون تلفن سبز

<h3 dir="ltr">English summary</h3>

<p dir="ltr">This repository holds three modifications for a standard, non-NFC
Mi Band 4 (Cinco M) on English stock firmware <b>1.0.9.70</b> and resource
pack <b>V97</b>:</p>

<ol dir="ltr">
<li><b>Persian notification text.</b> A custom <code>.ft</code> font is written
to the band with Gadgetbridge's File Installer, and a small Gadgetbridge fork
does Arabic shaping and right-to-left ordering on the phone, because the band
draws glyphs left to right and does no shaping.</li>
<li><b>Answer a call with the mute button.</b> The band has no speaker or
microphone, so it only sends a message. The message it already sends for the
"mute" button is turned into "answer" by the fork
(<code>ANSWER_ON_MUTE = true</code>). The red reject button is unchanged.</li>
<li><b>Green phone icon on the call screen.</b> One image (number 142) in
resource pack V97 is replaced, so the mute icon on the call screen becomes a
green answer phone.</li>
</ol>

<p dir="ltr"><b>No firmware was flashed or patched.</b> Fonts and resource
packs are written by Gadgetbridge's own File Installer. Ready-made files are in
<code>files/</code>; the APK is a Release asset; source changes are in
<code>gadgetbridge-patch/</code> (base commit
<code>a0948ee1cbc2a870f91d313f8e37df5f524465f7</code> of
<a href="https://github.com/Freeyourgadget/Gadgetbridge">Gadgetbridge</a>,
GPLv3). Build tools are in <code>tools/</code>; Persian instructions are in
<code>docs/fa/</code>.</p>

<p dir="ltr"><b>Tested on real hardware:</b> the green phone icon and the
resource pack write were verified on the band, and the mute button was measured
to send <code>0x09</code> (<code>CALL_IGNORE</code>). The reply path in the fork
was verified on a Poco X7 Pro (HyperOS, Android 17). The final look of the
corrected Persian font on the band was <b>not</b> checked by the author.</p>

---

## این مخزن چیست

سه تغییر برای **Mi Band 4 استاندارد، بدون NFC** (مدل Cinco M) روی فریمور
انگلیسی **1.0.9.70** و بسته منابع **V97**. هیچ فریموری نوشته یا دست‌کاری
نشده است؛ فونت و بسته منابع با «File Installer» خود گجت‌بریج نوشته می‌شوند.

| تغییر | کجا | چه چیزی عوض شد |
|---|---|---|
| متن فارسی در اعلان و ساعت | بند + گوشی | فونت سفارشی روی بند، شکل‌دهی و راست‌به‌چپ در اپ |
| دکمه بی‌صدا = پاسخ تماس | گوشی | فورک گجت‌بریج، `ANSWER_ON_MUTE = true` |
| آیکون تلفن سبز در صفحه تماس | بند | تصویر ۱۴۲ در بسته منابع ۹۷ |

## فهرست فایل‌ها

| مسیر | چیست |
|---|---|
| `files/persian-fixed.ft` | فونت فارسی اصلاح‌شده (حروف چسبیده، لاتین و رقم و فاصله سالم) |
| `files/mb4-stock-font-v1.ft` | فونت اصلی بند — **راه بازگشت** |
| `files/mb4-v97-call-green.res` | بسته منابع ۹۷ با آیکون تلفن سبز |
| `files/mb4-v97-stock.res` | بسته منابع اصلی ۹۷ — **راه بازگشت** |
| `files/mb4-v97-call-green-preview.png` | تصویر آیکون قدیم و نو |
| `gadgetbridge-patch/` | همه تغییرهای فورک: patch فایل‌های عوض‌شده + فایل‌های نو |
| `tools/` | ابزار خواندن/نوشتن `.ft` و `.res` و ساخت فونت فارسی |
| `docs/fa/` | راهنمای فارسی هر بخش (نصب، ساخت اپ، بازگشت، اندازه‌گیری دکمه) |
| Releases | APK ساخته‌شده فورک (`app-mainline-debug.apk`، امضای دیباگ) |

## هش فایل‌ها (SHA-256)

```
38258008812b91bd03ff070989b3c843baedfc0cfcf6f69f63bc7ef606c116b0  files/persian-fixed.ft         32,844 بایت
85610d5bdb8cf11b44577b19fb9dc3260caec2d7fb1e863debdb0e4a55b342b7  files/mb4-stock-font-v1.ft     1,815,637 بایت
e46205a49a15e4376c14719af130f744f48137ac479a1a13332560165e584024  files/mb4-v97-call-green.res    1,159,176 بایت
ec749384de7d11b16d948b98633f9c0b6713ec9c9b077d0dc0f5f742f549e54b  files/mb4-v97-stock.res         1,161,015 بایت
302975fcda243a8cd35904d0a74adc59db63dcac8613c0fb11475cc3203b2901  APK (Release، نسخه ۳)          22,428,074 بایت
```

## نصب — بخش ۱: آیکون تلفن سبز (بسته منابع)

1. باتری بند **بالای ۵۰٪** باشد.
2. `files/mb4-v97-call-green.res` را روی گوشی دانلود کن.
3. Gadgetbridge ← کارت بند ← منوی سه‌نقطه ← **File Installer** ← همان فایل.
4. تا پایان صبر کن. وسط نصب بند را دور نکن و گوشی را نزدیک نگه دار.
5. صفحه تماس را باز کن: پایین صفحه باید تلفن سبز باشد.

بازگشت: همان مرحله‌ها با `files/mb4-v97-stock.res`.

## نصب — بخش ۲: فونت فارسی

1. `files/persian-fixed.ft` را دانلود کن.
2. همان مسیر: File Installer ← فایل `.ft` ← `Install` ← صبر تا پایان. بند ریست می‌شود.
3. یک اعلان انگلیسی و یک اعلان فارسی بفرست: اسم فرستنده، متن لاتین، رقم و
   ساعت باید دیده شوند و حروف فارسی چسبیده باشند.
4. اگر حروف چسبیده نبودند، اپ فورک روی گوشی نصب نیست (شکل‌دهی در گوشی انجام می‌شود).
5. اگر حروف فارسی مربع شدند، فونت نسخه دو بایتی لازم است؛ در Issues بگو.

بازگشت: همان مرحله‌ها با `files/mb4-stock-font-v1.ft`. فقط جدول فونت عوض می‌شود.

## نصب — بخش ۳: APK فورک (دکمه بی‌صدا = پاسخ تماس)

APK در بخش **Releases** همین مخزن است (`app-mainline-debug.apk`).

1. APK را نصب کن. اگر Gadgetbridge رسمی نصب است، امضای دیباگ با امضای رسمی
   یکی نیست: اول نسخه رسمی را حذف کن. **کلید جفت‌شدن را از قبل پشتیبان بگیر.**
2. مجوزها: Phone و Answer phone calls، سرویس دسترس‌پذیری «Gadgetbridge call
   answer» (اول `Allow restricted settings`)، Autostart، باتری بدون محدودیت.
3. در اپ `ANSWER_ON_MUTE` روشن است؛ دکمه بی‌صدا روی بند تماس را پاسخ می‌دهد.
4. عیب این طرح: با روشن بودن این گزینه، دکمه بی‌صدا دیگر تماس را ساکت نمی‌کند.

مرحله‌های کامل و عیب‌یابی لاگ: `docs/fa/app-build.md` و `docs/fa/checklist.md`.

## ساخت خودت

```sh
# فونت فارسی از فونت وزیرمتن (OFL)
python3 tools/persian_font.py build fonts/Vazirmatn-Medium.ttf \
    --variant forms --out out/persian-fixed.ft --map out/map_forms.json
python3 tools/mbfont.py roundtrip out/persian-fixed.ft   # باید identical بدهد

# بسته منابع با آیکون سبز
python3 tools/mb4res.py --help   # list / dump / sheet
python3 tools/mb4icon.py DECK OUT
```

پیش‌نیاز پایتون: `pillow`, `uharfbuzz`, `freetype-py`. فونت وزیرمتن را از
<https://github.com/rastikerdar/vazirmatn> بگیر و در `fonts/` بگذار.

## هشدارها

- فریمور بند را عوض نکن. نوشتن فریمور دست‌ساز به خاموش کردن بررسی امضا در دو
  اسلات فلش نیاز دارد و اگر هر دو خراب شوند بند زنده نمی‌شود.
- باتری بند بالای ۵۰٪ باشد. وسط نوشتن فونت یا بسته منابع، بند را دور نکن.
- این کار روی بند واقعی تست شده، ولی مسئولیت با خودت است. دو فایل بازگشت بالا
  را قبل از شروع روی گوشی داشته باش.

## اعتبارها

- [Gadgetbridge](https://github.com/Freeyourgadget/Gadgetbridge) و همه
  مشارکت‌کنندگانش. این مخزن یک فورک کوچک از Gadgetbridge است؛ بخش اپ زیر
  **GPLv3** است (فایل `LICENSE`).
- فونت [Vazirmatn](https://github.com/rastikerdar/vazirmatn) با مجوز OFL.
- اندازه‌گیری پیام دکمه بی‌صدا، نوشتن بسته منابع و فونت روی بند واقعی
  Mi Band 4 (فریمور 1.0.9.70، منابع V97) انجام و تأیید شد.
- APK با امضای دیباگ ساخته شده است؛ کلید امضا در این مخزن نیست.
