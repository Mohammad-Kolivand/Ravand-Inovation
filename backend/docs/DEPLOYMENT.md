# راهنمای استقرار پروژه روند نوآوری

این مخزن عمومی شامل بک‌اند Django در ریشه و فرانت‌اند Next.js در پوشه frontend/ است. این راهنما مراحل پایه را توضیح می‌دهد؛ استقرار واقعی نیازمند تنظیم زیرساخت و مقادیر محیطی در مقصد است.

## پیش‌نیازها
- Git
- Python و pip مطابق نیازمندی‌های بک‌اند
- Node.js نسخه 20 یا بالاتر و npm
- Docker و Docker Compose
- دامنه و گواهی TLS معتبر برای محیط عمومی

## دریافت پروژه
```bash
git clone https://github.com/Mohammad-Kolivand/ravand-innovation.git
cd ravand-innovation
```

## پیکربندی بک‌اند
```bash
cp .env.example .env
```
مقادیر امن و واقعی را تنظیم کنید: DJANGO_SECRET_KEY، DJANGO_DEBUG=False، DJANGO_ALLOWED_HOSTS، اطلاعات PostgreSQL، CORS_ALLOWED_ORIGINS و CSRF_TRUSTED_ORIGINS. فایل .env نباید commit شود.

مقادیر NGINX_HOST و NGINX_PORT به‌ترتیب آدرس bind و پورت ورودی Nginx را مشخص می‌کنند. مقدار پیش‌فرض فقط روی localhost و پورت 8080 گوش می‌دهد.

## اجرای بک‌اند و Nginx
```bash
docker compose up --build -d
docker compose ps
docker compose logs -f api nginx
docker compose exec api python manage.py createsuperuser
```
در اجرای محلی، ورودی Nginx در http://127.0.0.1:8080 و health check در http://127.0.0.1:8080/health/ در دسترس است. API مستقیم نیز برای عیب‌یابی محلی روی http://127.0.0.1:8000 در دسترس می‌ماند. Nginx فایل‌های static و media عمومی را از volumeهای مشترک می‌خواند؛ پوشه private_media رزومه‌ها به Nginx mount نشده است.

برای worker:
```bash
docker compose --profile workers up -d celery-worker
```
Swagger در /api/docs/ و OpenAPI در /api/schema/ از طریق ورودی Nginx در دسترس هستند.

## پنل مدیریت

پنل اختصاصی از مسیر `/admin` در فرانت‌اند در دسترس است. ورود با نام کاربری و رمز عبور، نشست امن و CSRF انجام می‌شود. حساب‌های دارای رمز اولیه باید پیش از استفاده از پنل آن را تغییر دهند. نقش‌های Administrator، Product Manager، Content Manager، HR Manager، Support Manager و SEO Manager منوها و دسترسی‌های متفاوت دارند. مسیر پیش‌فرض Django Admin در بک‌اند عمداً منتشر نشده است.

## اجرای فرانت‌اند
```bash
cd frontend
cp .env.example .env.local
```
برای اجرای محلی، BACKEND_API_BASE_URL را روی آدرس API بک‌اند تنظیم کنید. در Production نیز همین متغیر باید در تنظیمات Vercel روی نشانی API Render قرار گیرد؛ مرورگر از مسیر هم‌مبدأ /api/backend عبور می‌کند تا کوکی نشست و CSRF به‌درستی منتقل شوند. سپس:
```bash
npm ci
npm run typecheck
npm run lint
npm run build
npm run start
```
Next.js را پشت reverse proxy با HTTPS یا روی پلتفرم میزبانی سازگار اجرا کنید.

## دامنه و شبکه
- دامنه سایت و API را به سرویس‌های مربوط متصل و TLS را فعال کنید.
- برای محیط عمومی، Nginx را پشت reverse proxy دارای TLS قرار دهید و NGINX_HOST/NGINX_PORT را متناسب با شبکه مقصد تنظیم کنید؛ از انتشار مستقیم HTTP عمومی بدون TLS خودداری کنید.
- origin دقیق فرانت‌اند را در CORS_ALLOWED_ORIGINS و CSRF_TRUSTED_ORIGINS ثبت کنید.
- پورت دیتابیس، Redis و ClamAV را در اینترنت عمومی منتشر نکنید.
- برای رزومه‌ها از فضای ذخیره‌سازی خصوصی و دسترسی کنترل‌شده استفاده کنید.
- بارگذاری رسانه در Render تا زمان اتصال فضای ذخیره‌سازی پایدار غیرفعال است؛ متغیر MEDIA_UPLOADS_ENABLED را فقط پس از پیکربندی storage پایدار فعال کنید.

## پیش از انتشار عمومی
- سرویس پیامکی واقعی انتخاب و تنظیم شود؛ تا آن زمان OTP عمداً غیرفعال است و درخواست آن HTTP 503 می‌دهد.
- سرویس ClamAV و فضای ذخیره‌سازی پایدار/خصوصی برای رزومه‌ها باید پیش از فعال‌سازی ارسال رزومه در Production provision شوند. پیکربندی Free فعلی دیسک پایدار ندارد؛ آپلود رزومه در صورت در دسترس نبودن اسکنر باید fail-closed بماند.
- متن اطلاعیه حریم خصوصی فرم تماس و استخدام و مدت نگهداری داده‌ها توسط شرکت تأیید شود.
- PostgreSQL، Redis، ClamAV، ذخیره‌سازی فایل و backup/restore در محیط مقصد آزمایش شوند.
- تنظیمات امنیتی، مجوزها، دامنه‌ها و گواهی TLS بازبینی شوند.
- تست امنیت مستقل و تست پذیرش کسب‌وکار انجام شود.

## نگهداری
```bash
docker compose logs -f api
docker compose logs -f nginx
docker compose logs -f db
docker compose logs -f clamav
docker compose down
```
از docker compose down -v در محیط دارای داده واقعی استفاده نکنید؛ volumeها را نیز حذف می‌کند.

## وضعیت استقرار
این مخزن کد و تنظیمات پایه را ارائه می‌کند؛ ایجاد زیرساخت واقعی، اتصال دامنه، TLS، تنظیم پیامک، تأیید متن حقوقی و تست امنیتی باید در محیط مقصد انجام شود. موفقیت CI یا build به‌تنهایی به معنی استقرار عملیاتی یا تأیید امنیت نهایی نیست.
