# راهنمای استقرار بک‌اند Ravand

ساختار مخزن فعلی:

    Ravand-Inovation/
    ├── backend/
    └── frontend/   (فعلاً خالی)

## اجرای محلی با Docker Compose

از پوشه backend اجرا کنید:

    cp .env.example .env

در فایل .env مقدار POSTGRES_PASSWORD را با یک رمز محلی قوی جایگزین کنید. سپس:

    docker compose up --build -d
    docker compose ps
    docker compose logs -f api nginx db clamav
    docker compose exec api python manage.py createsuperuser

- Nginx: http://127.0.0.1:8080
- API مستقیم برای عیب‌یابی محلی: http://127.0.0.1:8000
- Readiness و اتصال دیتابیس: /health/
- Liveness: /health/live/
- Swagger: /api/docs/
- OpenAPI: /api/schema/

برای اجرای worker محلی، فقط در صورت نیاز به taskهای پس‌زمینه:

    docker compose --profile workers up -d celery-worker

## تنظیم فضای ذخیره‌سازی Production

در Production از دیسک موقت کانتینر برای فایل‌های کاربر استفاده نکنید. بک‌اند از دو bucket مجزا در فضای S3-compatible پشتیبانی می‌کند:

1. Media bucket برای فایل‌های کتابخانه رسانه.
2. Private resume bucket برای رزومه‌ها؛ باید private باشد و دسترسی مستقیم عمومی نداشته باشد.

متغیرهای لازم:

- USE_S3_STORAGE=True
- AWS_ACCESS_KEY_ID
- AWS_SECRET_ACCESS_KEY
- AWS_STORAGE_BUCKET_NAME
- AWS_PRIVATE_RESUME_BUCKET_NAME
- AWS_S3_REGION_NAME
- AWS_S3_ENDPOINT_URL فقط برای ارائه‌دهنده‌هایی که endpoint اختصاصی دارند.

برای هر دو bucket رمزنگاری در حالت سکون و versioning را فعال کنید. دسترسی عمومی به bucket رزومه‌ها ممنوع است. فایل‌های رزومه فقط از endpoint مجاز دانلود و پس از اسکن موفق ClamAV ارائه می‌شوند. URL عمومی برای رزومه تولید نمی‌شود.

MEDIA_UPLOADS_ENABLED در Production فقط زمانی فعال باشد که bucketها و دسترسی‌های ذخیره‌سازی واقعاً آزمایش شده باشند. تنظیمات نمونه در .env.example قرار دارد.

## ClamAV

رزومه‌های استخدام قبل از دانلود باید اسکن شوند. اگر ClamAV در دسترس نباشد، درخواست آپلود fail-closed می‌شود و فایل پذیرفته نخواهد شد.

Docker Compose سرویس ClamAV را به‌صورت محلی اجرا می‌کند. Blueprint مربوط به Render نیز یک private service جداگانه برای ClamAV تعریف می‌کند.

## استقرار Render

فایل Blueprint در backend/render.yaml است. هنگام اتصال مخزن در Render، مسیر Blueprint را روی همین فایل تنظیم کنید. سرویس وب باید rootDir برابر backend داشته باشد.

Blueprint فعلی از منابع paid استفاده می‌کند:
- Web service: 0.5c-512mb
- PostgreSQL: 0.1c-256mb
- ClamAV private service: 1c-2g به‌همراه دیسک داده امضاها
- Key Value فعلاً برای cache/queue تعریف شده است.

قبل از Sync کردن Blueprint هزینه و منابع را در داشبورد Render بررسی کنید. این تغییرات در فایل YAML به‌تنهایی هیچ منبعی را ایجاد یا Deploy نمی‌کنند.

برای سرویس موجود، متغیرهای دارای sync: false را باید دستی در Environment سرویس تنظیم کنید؛ Render هنگام Sync یک Blueprint موجود الزاماً برای این مقادیر دوباره prompt نشان نمی‌دهد. مقادیر S3 باید قبل از Deploy نسخه‌ای که USE_S3_STORAGE=True دارد ثبت شوند.

## دیتابیس و پشتیبان‌گیری

- از Render Postgres با پلن paid یا دیتابیس مدیریت‌شده معادل استفاده کنید.
- PITR/backup دیتابیس را در داشبورد بررسی و فعال نگه دارید.
- bucketهای رسانه و رزومه باید versioning و سیاست نگهداری مشخص داشته باشند.
- حداقل یک بار بازیابی آزمایشی دیتابیس و فایل‌ها انجام دهید؛ وجود backup بدون آزمون restore کافی نیست.
- کلیدهای S3، رمز دیتابیس، DJANGO_SECRET_KEY و DSN مانیتورینگ را در Git commit نکنید.

## مانیتورینگ و لاگ

- لاگ‌ها به stdout/stderr فرستاده می‌شوند تا در لاگ‌های پلتفرم میزبانی قابل مشاهده باشند.
- Render برای CPU، حافظه، درخواست‌ها و دیتابیس نمودارهای Metrics دارد.
- برای گزارش خطاهای برنامه، SENTRY_DSN را تنظیم کنید. اگر DSN خالی باشد، Sentry غیرفعال می‌ماند.
- مسیر /health/ اتصال دیتابیس را بررسی می‌کند و برای health check سرویس مناسب است.
- هشدارهای مصرف دیسک/فضای bucket، خطاهای 5xx، شکست health check و خطاهای دیتابیس را در داشبورد میزبان تنظیم کنید.

## بررسی پیش از انتشار

    python manage.py check
    python manage.py check --deploy
    python manage.py makemigrations --check --dry-run
    python manage.py test
    python manage.py spectacular --file /tmp/openapi.yaml --validate --fail-on-warn

همچنین باید موارد زیر در محیط واقعی آزمایش شوند:

- ورود، خروج، CSRF و نقش‌های دسترسی.
- آپلود و دانلود رزومه فقط پس از اسکن موفق.
- رد فایل در زمان قطعی ClamAV.
- ذخیره فایل پس از Deploy مجدد.
- بازیابی backup دیتابیس و فایل‌ها.
- HTTPS، CORS، CSRF origins و دامنه‌های واقعی.
- هشدارهای Sentry و لاگ‌های عملیاتی.

این مخزن کد و پیکربندی را آماده می‌کند؛ ایجاد منابع واقعی، واردکردن کلیدهای محرمانه، اتصال دامنه، تأیید سیاست حریم خصوصی و اجرای آزمون restore باید در حساب زیرساخت مقصد انجام شود.


## Email authentication and notifications

Production must use a real SMTP provider. Configure EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, EMAIL_USE_TLS and DEFAULT_FROM_EMAIL in the hosting environment. Also set EMAIL_VERIFICATION_URL and PASSWORD_RESET_URL to the frontend routes that process the uid/token query parameters. Never commit SMTP credentials.

## Basic load smoke test

Install k6 on a trusted test machine and run the public endpoint smoke test against a staging deployment:

    BASE_URL=https://staging-api.example.com k6 run tests/load/public-api-smoke.js

The script exercises only the public liveness and job-list endpoints with a small ramp-up. It is not a substitute for a production-capacity test. Increase virtual users only after checking the staging resource limits and monitoring database, CPU and memory.
