# راهنمای فرانت‌اند Ravand

فرانت‌اند جدید با Next.js App Router، React و TypeScript در مسیر `frontend/` ساخته شده و راست‌چین و فارسی است.

## اجرای محلی

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

متغیر `NEXT_PUBLIC_API_URL` باید به origin بک‌اند اشاره کند؛ برای توسعه محلی مقدار پیش‌فرض `http://127.0.0.1:8000` است.

## مسیرهای پیاده‌سازی‌شده

- `/`: صفحه اصلی
- `/jobs`: فهرست و جست‌وجوی فرصت‌های شغلی
- `/jobs/[slug]`: جزئیات آگهی و ارسال رزومه PDF
- `/register`: ثبت‌نام با ایمیل
- `/login`: ورود با نام کاربری و رمز عبور
- `/verify-email`: تأیید ایمیل
- `/forgot-password` و `/reset-password`: بازیابی رمز
- `/dashboard`: پنل کارجو و درخواست‌های او
- `/employer`: مدیریت آگهی‌ها، انتشار، بایگانی و بررسی درخواست‌های کارفرما
- `/admin`: داشبورد منابع انسانی و مدیریت درخواست‌ها
- `/admin/users`: ایجاد کاربر، تخصیص نقش و فعال/غیرفعال‌سازی حساب

## احراز هویت و کوکی‌ها

فرانت‌اند از Session Authentication استفاده می‌کند و کوکی نشست را با `credentials: include` نگه می‌دارد. قبل از درخواست‌های تغییردهنده، CSRF token از `/api/v1/auth/csrf/` دریافت و در هدر `X-CSRFToken` ارسال می‌شود. توکن JWT در localStorage ذخیره نمی‌شود.

در محیط Production، دامنه فرانت‌اند باید در `CORS_ALLOWED_ORIGINS` و `CSRF_TRUSTED_ORIGINS` بک‌اند ثبت شود. برای استقرار بین originهای جداگانه، HTTPS و تنظیمات کوکی Secure/SameSite الزامی است. برخی مرورگرها کوکی‌های third-party را مسدود می‌کنند؛ استفاده از دامنه‌های هم‌سایت برای فرانت‌اند و API توصیه می‌شود.

## ایمیل

ثبت‌نام فقط با ایمیل انجام می‌شود. پس از ثبت‌نام، کاربر باید لینک تأیید را از ایمیل باز کند. صفحه تأیید `uid` و `token` را به endpoint تأیید می‌فرستد. صفحه ثبت‌نام امکان ارسال مجدد لینک را دارد. بازیابی رمز نیز با لینک ایمیلی انجام می‌شود.

در Render مقدارهای `EMAIL_VERIFICATION_URL` و `PASSWORD_RESET_URL` باید به مسیرهای واقعی همین فرانت‌اند اشاره کنند. اطلاعات SMTP فقط در متغیرهای محرمانه محیط استقرار تنظیم شوند.

## قرارداد API

- قرارداد کامل: `backend/docs/API_CONTRACT.md`
- Swagger: `/api/docs/`
- OpenAPI: `/api/schema/`

## استقرار Vercel

مخزن را در Vercel متصل کنید و Root Directory را `frontend` انتخاب کنید. متغیر `NEXT_PUBLIC_API_URL` را برابر origin عمومی API قرار دهید. Build Command پیش‌فرض `next build` است.

## اعتبارسنجی

```bash
npm install
npm run typecheck
npm run build
```

این نسخه رابط‌های اصلی عمومی و استخدام را پیاده‌سازی می‌کند. محتوای واقعی شرکت، تصاویر، سیاست حریم خصوصی نهایی و دامنه‌های رسمی باید توسط مالک محصول تأیید و جایگزین متن‌های عمومی شوند.
