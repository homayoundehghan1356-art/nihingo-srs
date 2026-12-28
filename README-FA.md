# 📦 مرور ژاپنی — اپ اندروید + نسخهٔ وب + به‌روزرسانی خودکار درس‌ها

اپ یادگیری ژاپنی «مرور ژاپنی» (واژه‌نامهٔ دولینگو + دورهٔ صوتی نصرت) به‌صورت یک اپ اندروید واقعی (APK) و یک نسخهٔ وب، با رابط کاربری تازه و **به‌روزرسانی خودکار شبانهٔ درس‌ها بدون نصب دوبارهٔ اپ**.

- 📱 **آخرین APK (Release):** `https://github.com/homayoundehghan1356-art/nihingo-srs/releases/latest` → فایل `nihongo-srs.apk`
- 📦 همین فایل داخل مخزن: `docs/apk/nihongo-srs.apk`
- 🔄 **فایل به‌روزرسانی محتوا (زنده):**
  - آدرس اصلی (وقتی نام مخزن `nihongo-srs` شود و Pages فعال باشد): `https://homayoundehghan1356-art.github.io/nihongo-srs/content/manifest.json`
  - آدرس فعلی مخزن (Pages): `https://homayoundehghan1356-art.github.io/nihingo-srs/content/manifest.json`
  - آدرس خام که همین حالا کار می‌کند: `https://raw.githubusercontent.com/homayoundehghan1356-art/nihingo-srs/main/docs/content/manifest.json`
- 🖥 نسخهٔ وب (بعد از فعال‌شدن Pages): `https://homayoundehghan1356-art.github.io/nihingo-srs/content/`
- 🌐 صفحهٔ دانلود (بعد از فعال‌شدن Pages): `https://homayoundehghan1356-art.github.io/nihingo-srs/`

> **وضعیت فعلی مخزن:** نام مخزن فعلاً `nihingo-srs` است و GitHub Pages هنوز فعال نشده؛ اپ هر سه آدرس بالا را به‌ترتیب امتحان می‌کند و الان از آدرس خام (raw) به‌روزرسانی می‌گیرد. برای فعال‌کردن Pages: مخزن → Settings → Pages → Source: «Deploy from a branch» → Branch: `main` / پوشهٔ `/docs` → Save.
>
> فایل workflow آماده در `ci/build-apk.yml` است؛ چون اتصال Pickle مجوز `workflows` ندارد، این فایل به `.github/workflows/` هل نشد. برای ساخت خودکار APK با Actions، در GitHub وارد مخزن شو → Add file → Create new file → مسیر `.github/workflows/build-apk.yml` → محتوای `ci/build-apk.yml` را بچسبان → Commit.

---

## ۱) ساختار پروژه

```
.
├── README-FA.md                       ← همین راهنما
├── .github/workflows/build-apk.yml    ← ساخت خودکار APK + انتشار Pages و Release
├── docs/                              ← هرچه در GitHub Pages منتشر می‌شود
│   ├── index.html                     ← صفحهٔ دانلود
│   ├── .nojekyll
│   └── content/
│       ├── index.html                 ← خود اپ (رابط کاربری جدید + منطق OTA)
│       ├── manifest.json              ← نسخه و فهرست فایل‌های محتوا
│       ├── words.js                   ← ۲۰۸ لغت + تلفظ هجایی انگلیسی
│       ├── audio-map.js               ← نقشهٔ برش‌های صدا
│       ├── audio.mp3                  ← صدای واقعی ژاپنی (۲۰۸ لغت)
│       ├── nosrat-lessons.js          ← متن و گام‌های ۸ درس نصرت
│       ├── nosrat-01.mp3 … nosrat-08.mp3
│       └── Vazirmatn-*.ttf
├── scripts/
│   ├── publish_content.py             ← انتشار محتوای تازه + بالا بردن نسخهٔ manifest
│   └── make_icons.py                  ← ساخت آیکون‌های اپ (اختیاری)
└── nihongo-apk/                       ← پروژهٔ اندروید (Gradle، WebView سبک)
    ├── app/src/main/
    │   ├── AndroidManifest.xml
    │   ├── java/com/homayoun/nihongosrs/MainActivity.java
    │   ├── res/…                      ← آیکون adaptive، تم روشن/تاریک
    │   └── assets/www/                ← همان فایل‌های docs/content داخل اپ
    └── gradlew, gradle/wrapper/…
```

## ۲) چه چیزهایی در اپ هست؟

- **لایتنر (۵ جعبه + مرور امروز):** کارت لغت با هجی انگلیسی درشت (`de-ka-ke-ma-su`) و خط ژاپنی کم‌رنگ؛ دکمه‌های «گوش بده» و «آرام ۰.۷×»؛ چهار دکمهٔ یادآوری: دوباره / سخت / خوب / عالی؛ نوار پیشرفت لایتنر (سهم هر جعبه) و شمارندهٔ هر جعبه.
- **نصرت نسخهٔ ۲:** ۸ درس آرام با ۳۸۰ گام و حدود ۳۸ دقیقه صدا؛ پخش‌کننده با سرعت `۰.۷×` تا `۱.۱۵×` و مکث اضافهٔ «عادی / راحت / خیلی آرام»؛ رمز حافظه، بخش‌بندی از آخر به اول، شمارش معکوس مکث.
- **آزمون:** ژاپنی→فارسی، فارسی→ژاپنی، شنیداری؛ امتیاز و دقت.
- **لغات:** جست‌وجوی فارسی/انگلیسی/روماجی/هجی، فیلترها (امروز، جدید، ضعیف، نشانه‌دار، مسلط).
- **آمار:** روزهای پیاپی، توزیع جعبه‌ها، وضعیت صدا، و کارت «به‌روزرسانی درس‌ها».
- **حالت روشن/تاریک/خودکار** با دکمهٔ ماه/خورشید در بالای صفحه.
- کاملاً **آفلاین** (همهٔ صداها و لغت‌ها داخل اپ هستند)، راست‌به‌چپ، فونت وزیرمتن.
- **هیچ اطلاعات شخصی، ایمیل، رمز یا دادهٔ خصوصی داخل فایل‌ها نیست.**

## ۳) به‌روزرسانی خودکار درس‌ها (OTA) چطور کار می‌کند؟

```
[شب: مینی‌اپ Pickle لغت/درس تازه می‌سازد]
        │
        ▼
python3 scripts/publish_content.py
   ├─ فایل‌های تازه را از mini-apps/nihongo-srs/ به docs/content/ کپی می‌کند
   ├─ manifest.json را با version + 1 و updatedAt تازه می‌نویسد
   ├─ همان محتوا را به assets/www اپ اندروید هم کپی می‌کند
   └─ خلاصهٔ شمارش‌ها (لغت، برش صدا، درس، حجم) را چاپ می‌کند
        │
        ▼
git add -A && git commit -m "content: update lessons" && git push
        │
        ▼
GitHub Actions: APK تازه می‌سازد + docs/ را روی GitHub Pages می‌گذارد
        │
        ▼
گوشی دوستان: در اولین باز کردن اپ (یا دکمهٔ «به‌روزرسانی درس‌ها» در تب آمار)
   ├─ content/manifest.json از GitHub Pages خوانده می‌شود
   ├─ اگر version آنلاین > نسخهٔ نصب‌شده بود:
   │     words.js / audio-map.js / nosrat-lessons.js / audio.mp3 / mp3های تازه
   │     دانلود و در Cache Storage ذخیره می‌شوند
   ├─ پیام «درس جدید اضافه شد! ✨» نشان داده می‌شود
   └─ پیشرفت لایتنر (localStorage: srs_…، fav_…، day_…) هیچ دست‌نخورده می‌ماند
```

- آدرس سرور در یک خط ثابت داخل `docs/content/index.html` است:
  `var CONTENT_MANIFEST_URL = 'https://homayoundehghan1356-art.github.io/nihongo-srs/content/manifest.json';`
- دو آدرس پشتیبان هم کنارش هست: `CONTENT_MANIFEST_FALLBACK_URL` (همین مخزن فعلی با نام `nihingo-srs`) و `CONTENT_MANIFEST_RAW_URL` (فایل خام مخزن که حتی قبل از فعال‌شدن GitHub Pages کار می‌کند)؛ اگر آدرس اصلی در دسترس نبود خودکار امتحان می‌شوند و وقتی مخزن `nihongo-srs` شود، آدرس اصلی کار می‌کند.
- اگر روزی نام کاربری یا مخزن عوض شد، فقط همین یک خط را تغییر بده (اسکریپت `publish_content.py` لازم نیست عوض شود).
- اپ بدون اینترنت هم کامل کار می‌کند؛ اگر دانلود ناموفق باشد بی‌صدا نسخهٔ آفلاین را ادامه می‌دهد.
- در `manifest.json` این فیلدها هست: `version`، `updatedAt`، `changelog`، `wordsUrl`، `audioMapUrl`، `audioUrl`، `nosratLessonsUrl`، `lessons[]` (شماره، عنوان، فایل mp3، مدت، حجم)، `sizes`، `fingerprints` و `counts`.
- فقط فایل‌های متنی کوچک همیشه تازه می‌شوند؛ mp3ها فقط وقتی حجمشان عوض شده باشد دانلود می‌شوند (به صرفه‌جویی اینترنت گوشی).

### انتشار دستی محتوا

```bash
# پیش‌نمایش بدون نوشتن چیزی:
python3 scripts/publish_content.py --dry-run

# انتشار عادی (فقط اگر محتوا عوض شده باشد نسخه یکی بالا می‌رود):
python3 scripts/publish_content.py

# اگر خواستی بی‌دلیل نسخه را بالا ببری:
python3 scripts/publish_content.py --bump

# سپس:
git add -A
git commit -m "content: انتشار درس‌های تازه"
git push
```

## ۴) ساخت APK با GitHub Actions

فایل `.github/workflows/build-apk.yml` با هر `push` روی شاخهٔ `main` یا با دکمهٔ دستی (Actions → Build APK & Deploy Content → Run workflow) این کارها را انجام می‌دهد:

1. JDK 17 و Android SDK را نصب می‌کند.
2. در `nihongo-apk/` دستور `./gradlew assembleDebug` را اجرا می‌کند.
3. `app-debug.apk` را به‌عنوان artifact با نام `nihongo-srs-debug-apk` آپلود می‌کند.
4. همان فایل را با نام `nihongo-srs.apk` در Releases با تگ `apk-latest` می‌گذارد (لینک مستقیم برای دوستان).
5. پوشهٔ `docs/` را روی GitHub Pages منتشر می‌کند.

**نکتهٔ یک‌باره:** در مخزن GitHub به Settings → Pages برو و Source را روی **GitHub Actions** بگذار (ورک‌فلو هم تلاش می‌کند خودش فعال کند). سپس آدرس‌های بالا زنده می‌شوند.

### گرفتن APK

- ساده‌ترین راه: صفحهٔ Releases → `https://github.com/homayoundehghan1356-art/nihingo-srs/releases/latest` → فایل `nihongo-srs.apk` را دانلود کن.
- یا از تب Actions → آخرین اجرا → بخش Artifacts → `nihongo-srs-debug-apk`.

APK دیباگ با کلید دیباگ اندروید امضا شده و روی هر گوشی اندرویدی (اندروید ۷ به بالا) مستقیم نصب می‌شود («نصب از منابع ناشناس» را در گوشی اجازه بده).

## ۵) عوض کردن رابط کاربری اپ

- فایل اصلی اپ: `docs/content/index.html` (نسخهٔ وب و نسخهٔ داخل APK یکی هستند).
- بعد از هر تغییر در `docs/content/index.html`، برای هم‌سان شدن نسخهٔ داخل APK:
  ```bash
  python3 scripts/publish_content.py --bump
  ```
  (این اسکریپت `docs/content/*` را در `nihongo-apk/app/src/main/assets/www/` هم کپی می‌کند.)
- کلیدهای ذخیره‌سازی پیشرفت عوض نشده‌اند تا اگر کسی از نسخهٔ قبلی می‌آمد، مرورهایش حفظ شود:
  `srs_<wordId>`، `fav_<wordId>`، `day_<YYYY-MM-DD>`، `nosrat2_pos_<n>`، `nosrat2_done_<n>`.

## ۶) پروژهٔ اندروید

- بسته (package): `com.homayoun.nihongosrs`
- نام اپ: «مرور ژاپنی»
- حداقل اندروید: ۷ (API 24)، هدف: اندروید ۱۴ (API 34)
- بدون کتابخانهٔ سنگین: فقط `androidx.webkit` برای `WebViewAssetLoader` + یک `WebView`
- `MainActivity.java`:
  - اپ را از `https://appassets.androidplatform.net/assets/www/index.html` سرو می‌کند (مبدأ امن https تا `localStorage`، `Cache Storage` و `fetch` برای OTA کار کنند).
  - `setMediaPlaybackRequiresUserGesture(false)` تا درس‌های نصرت بدون لمس دوباره پخش شوند.
  - پخش صدا، راست‌به‌چپ، تم روشن/تاریک سیستم، نوار وضعیت هم‌رنگ.
  - مجوزها فقط `INTERNET` و `ACCESS_NETWORK_STATE` (برای بررسی درس‌های تازه).
  - لینک‌های بیرونی (مثل صفحهٔ Releases) در مرورگر گوشی باز می‌شوند.

## ۷) پرسش‌های رایج

- **اینترنت ندارم؟** اپ کامل آفلاین کار می‌کند.
- **پیشرفتم پاک می‌شود؟** نه؛ به‌روزرسانی درس‌ها فقط فایل‌های محتوا را در Cache Storage عوض می‌کند و به `localStorage` پیشرفت دست نمی‌زند.
- **نسخهٔ فعلی محتوا را از کجا ببینم؟** تب «آمار» → کارت «به‌روزرسانی درس‌ها» → «نسخهٔ محتوا».
- **اگر سرور درس‌ها در دسترس نباشد؟** اپ بی‌صدا از نسخهٔ آفلاین خودش استفاده می‌کند.
