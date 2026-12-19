# روند | Ravand Innovation

مخزن یکپارچه پروژه روند نوآوری با دو مسیر مستقل:

- backend/: بک‌اند Django REST Framework
- frontend/: فرانت‌اند Next.js و TypeScript، شامل وب‌سایت عمومی و پنل‌های کارجو، کارفرما و مدیریت.

## فناوری‌ها

**Backend:** Python، Django REST Framework، PostgreSQL، Redis، Celery، OpenAPI و S3-compatible storage.

**Frontend:** Next.js، React، TypeScript و رابط فارسی RTL.

## فناوری‌های بک‌اند

Python، Django 5.2، Django REST Framework، PostgreSQL، Redis، Celery، JWT و Session Authentication، OpenAPI، Docker Compose و S3-compatible object storage.

## اجرای محلی

از پوشه backend اجرا کنید:

    cp .env.example .env
    docker compose up --build -d
    docker compose ps
    docker compose exec api python manage.py createsuperuser

API در http://127.0.0.1:8000، سلامت سرویس در /health/، مستندات Swagger در /api/docs/ و OpenAPI در /api/schema/ در دسترس است.

## تست و اعتبارسنجی

    python manage.py check
    python manage.py makemigrations --check --dry-run
    python manage.py test
    python manage.py spectacular --file /tmp/openapi.yaml --validate --fail-on-warn

## احراز هویت

- ثبت‌نام عمومی با نام کاربری، ایمیل و رمز عبور انجام می‌شود.
- لینک تأیید به ایمیل ثبت‌شده ارسال می‌شود و تا پیش از تأیید، ورود ممکن نیست.
- بازیابی رمز عبور و ارسال مجدد لینک تأیید از طریق ایمیل انجام می‌شود.
- ورود با نام کاربری و رمز عبور است؛ هیچ OTP، درگاه پیامکی یا تأیید تلفن وجود ندارد.
- ایمیل مدیریتی نیز هنگام تغییر باید دوباره تأیید شود.

## فایل‌ها و امنیت

- رزومه‌ها در فضای ذخیره‌سازی خصوصی جداگانه نگهداری می‌شوند و URL عمومی ندارند.
- روی سرور خود پروژه، رسانه و رزومه می‌توانند روی volumeهای پایدار و جداگانه فایل‌سیستم ذخیره شوند؛ S3-compatible اختیاری است.
- رزومه‌ها قبل از قابل دانلود شدن باید از ClamAV عبور کنند.
- تنظیمات Production، دامنه‌ها و کلیدها نباید در Git ذخیره شوند.

## مستندات

- docs/API_CONTRACT.md: قرارداد API
- docs/DEPLOYMENT.md: راهنمای استقرار
- docs/FRONTEND_GUIDE.md: وضعیت فرانت‌اند

## وضعیت فعلی توسعه

محیط Docker Compose برای توسعه و آزمایش محلی است. استقرار نهایی روی سرور خود پروژه در مرحله‌ای جداگانه انجام می‌شود؛ در این مرحله هیچ تنظیم یا سرویس وابسته به ارائه‌دهنده میزبانی خارجی لازم نیست. موفقیت CI به‌تنهایی جایگزین آزمون یکپارچه API با فرانت‌اند نیست.


## اجرای فرانت‌اند

راهنمای مسیرها و اجرای فرانت‌اند در README ریشه مخزن و قرارداد اتصال API در `docs/API_CONTRACT.md` نگهداری می‌شود.
