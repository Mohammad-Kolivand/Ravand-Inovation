# راه‌اندازی و آماده‌سازی بک‌اند Ravand

این راهنما برای توسعه و آزمایش محلی نوشته شده است. استقرار نهایی روی سرور خود پروژه، پس از تکمیل توسعه و اتصال فرانت‌اند، در مرحله‌ای جداگانه انجام می‌شود.

## پیش‌نیازهای توسعه

- Docker و Docker Compose
- Git
- حداقل 4 گیگابایت RAM آزاد برای اجرای هم‌زمان PostgreSQL، Redis، API و ClamAV
- پورت‌های محلی 5433، 6380، 8000 و 8080 آزاد باشند.

## اجرای محلی

از پوشه backend:

    cp .env.example .env

در فایل `.env` مقدارهای `DJANGO_SECRET_KEY` و `POSTGRES_PASSWORD` را برای محیط محلی تغییر دهید. سپس اجرا کنید:

    docker compose up --build -d
    docker compose ps

برای مشاهده لاگ‌ها:

    docker compose logs -f api db redis clamav nginx

پس از سالم شدن سرویس‌ها، API در آدرس‌های زیر در دسترس است:

- API مستقیم: http://127.0.0.1:8000
- API از مسیر Nginx: http://127.0.0.1:8080
- Readiness و اتصال دیتابیس: http://127.0.0.1:8000/health/
- Liveness: http://127.0.0.1:8000/health/live/
- Swagger: http://127.0.0.1:8000/api/docs/
- OpenAPI: http://127.0.0.1:8000/api/schema/

برای ساخت مدیر اولیه:

    docker compose exec api python manage.py createsuperuser

برای اجرای worker وظایف پس‌زمینه، در صورت نیاز:

    docker compose --profile workers up -d celery-worker

## تنظیمات توسعه

- ایمیل‌ها در حالت پیش‌فرض به کنسول بک‌اند نوشته می‌شوند؛ لینک تأیید و بازیابی رمز را از لاگ سرویس API بردارید.
- محیط محلی از HTTP استفاده می‌کند؛ مقدار `DJANGO_DEBUG` از `.env` خوانده می‌شود تا کوکی‌های نشست و CSRF در مرورگر محلی قابل استفاده باشند.
- دیتابیس Compose از PostgreSQL استفاده می‌کند، حتی اگر مقدار `DB_ENGINE` در فایل نمونه SQLite باشد.
- Redis برای cache و صف Celery اجرا می‌شود.
- ClamAV برای اسکن رزومه‌ها فعال است. اولین راه‌اندازی ممکن است به‌دلیل دریافت امضاهای ضدبدافزار زمان‌بر باشد.
- فایل‌های رزومه در volume خصوصی جدا از رسانه عمومی نگهداری می‌شوند و از Nginx به‌صورت عمومی سرو نمی‌شوند.
- برای اجرای فرانت‌اند، مقدار `NEXT_PUBLIC_API_URL` باید به API مستقیم محلی اشاره کند و مبدأ فرانت‌اند در `CORS_ALLOWED_ORIGINS` و `CSRF_TRUSTED_ORIGINS` ثبت شده باشد.

## فضای ذخیره‌سازی فایل‌ها

در توسعه محلی و روی سرور خود پروژه، فایل‌های رسانه و رزومه می‌توانند روی فایل‌سیستم پایدار و volumeهای جداگانه نگهداری شوند. Docker Compose از volumeهای مستقل `media_data` و `private_resume_data` استفاده می‌کند. مسیر رزومه خصوصی به Nginx mount نشده و URL عمومی ندارد؛ فقط endpoint مجاز پس از اسکن موفق فایل را ارائه می‌کند.

S3-compatible اختیاری است و فقط در صورت انتخاب فضای ذخیره‌سازی object باید این متغیرها تنظیم شوند:

- `USE_S3_STORAGE=True`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_STORAGE_BUCKET_NAME`
- `AWS_PRIVATE_RESUME_BUCKET_NAME`
- `AWS_S3_REGION_NAME`
- `AWS_S3_ENDPOINT_URL` (در صورت نیاز ارائه‌دهنده)

Bucket رزومه باید خصوصی باشد. دسترسی مستقیم عمومی به رزومه‌ها ممنوع است و دانلود فقط از endpoint مجاز و پس از اسکن موفق امکان‌پذیر است.

## ایمیل

برای توسعه، backend کنسولی ایمیل کافی است. پیش از استفاده واقعی باید SMTP معتبر تنظیم شود:

- `EMAIL_HOST`
- `EMAIL_PORT`
- `EMAIL_HOST_USER`
- `EMAIL_HOST_PASSWORD`
- `EMAIL_USE_TLS`
- `DEFAULT_FROM_EMAIL`
- `EMAIL_VERIFICATION_URL`
- `PASSWORD_RESET_URL`

رمز SMTP و سایر secretها نباید در Git یا پیام‌های عمومی قرار بگیرند.

## آزمون‌های بک‌اند

از پوشه backend و در محیط مجازی دارای وابستگی‌ها:

    python manage.py check
    python manage.py makemigrations --check --dry-run
    python manage.py test
    python manage.py spectacular --file /tmp/openapi.yaml --validate --fail-on-warn

در Docker:

    docker compose exec api python manage.py check
    docker compose exec api python manage.py test

## بررسی‌های لازم پیش از تحویل بک‌اند به فرانت‌اند

- ثبت‌نام، تأیید ایمیل، ارسال مجدد لینک و بازیابی رمز.
- ورود، خروج، CSRF و حفظ نشست مرورگر.
- کنترل دسترسی نقش‌ها و مالکیت کارفرما روی فرصت‌های شغلی و درخواست‌ها.
- فهرست عمومی مشاغل، جزئیات، ثبت درخواست و مشاهده درخواست‌های خود کارجو.
- آپلود PDF، رد فایل نامعتبر و رد آپلود در صورت در دسترس نبودن ClamAV.
- عدم امکان دانلود رزومه توسط کاربر غیرمجاز یا قبل از اسکن موفق.
- پنل کارفرما، پنل HR/Admin و خروجی CSV.
- قرارداد OpenAPI و سازگاری پاسخ‌ها با کلاینت فرانت‌اند.

## یادداشت مرحله سرور

جزئیات استقرار روی سرور، دامنه و TLS، reverse proxy، firewall، backup/restore، سیاست نگهداری فایل‌ها و مانیتورینگ را پس از پایان توسعه و با توجه به سیستم‌عامل و ساختار سرور واقعی تعیین می‌کنیم. این مرحله خارج از محدوده اجرای محلی فعلی است.
