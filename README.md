# Ravand Innovation

پروژه یکپارچه روند نوآوری شامل بک‌اند Django REST Framework و فرانت‌اند Next.js فارسی و راست‌چین.

## ساختار

- `backend/`: API، احراز هویت ایمیلی، مدیریت محتوا، استخدام، ذخیره‌سازی خصوصی و زیرساخت.
- `frontend/`: وب‌سایت عمومی، ثبت‌نام و ورود، تأیید ایمیل، بازیابی رمز، پنل کارجو، پنل کارفرما و پنل مدیریت.

## اجرای بک‌اند

```bash
cd backend
cp .env.example .env
# مقادیر محلی را در .env تنظیم کنید
docker compose up --build -d
```

API: http://127.0.0.1:8000  
Swagger: http://127.0.0.1:8000/api/docs/

## اجرای فرانت‌اند

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

وب‌سایت: http://localhost:3000

متغیر ضروری:
- `NEXT_PUBLIC_API_URL`: آدرس API بک‌اند.

## احراز هویت

ثبت‌نام با ایمیل انجام می‌شود. کاربر باید لینک تأیید ایمیل را باز کند تا بتواند وارد شود. ارسال مجدد لینک و بازیابی رمز نیز ایمیلی است. هیچ سرویس پیامکی، OTP یا تأیید شماره تلفن برای حساب کاربری وجود ندارد؛ شماره تماس فقط در فرم درخواست استخدام به‌عنوان راه ارتباطی دریافت می‌شود.

## مسیرهای اصلی فرانت‌اند

- `/`: وب‌سایت عمومی
- `/jobs`: فهرست فرصت‌های شغلی
- `/jobs/{slug}`: جزئیات شغل و فرم درخواست با رزومه PDF
- `/register`, `/login`: ثبت‌نام و ورود
- `/verify-email`: تأیید ایمیل
- `/forgot-password`, `/reset-password`: بازیابی رمز
- `/dashboard`: پنل کارجو
- `/employer`: پنل کارفرما
- `/admin`, `/admin/users`: پنل مدیریت و نقش‌ها

## CI

GitHub Actions به‌صورت مستقل:
- Django checks، migration consistency، تست‌ها و اعتبارسنجی OpenAPI
- نصب، TypeScript check و production build فرانت‌اند

## استقرار Production

فرانت‌اند در Vercel با Root Directory برابر `frontend` و مقدار `NEXT_PUBLIC_API_URL` قابل استقرار است. بک‌اند از طریق Blueprint در `backend/render.yaml` روی Render قابل استقرار است.

پیش از انتشار واقعی باید دامنه‌ها و CORS/CSRF، SMTP، S3-compatible buckets (یک bucket رسانه و یک bucket خصوصی رزومه)، ClamAV، Sentry و پشتیبان‌گیری تنظیم و آزمایش شوند. Blueprint شامل منابع پولی است؛ آن را بدون بررسی هزینه و تأیید مالک حساب Sync نکنید. هیچ secret یا رمز عبوری نباید وارد Git شود.

جزئیات در `backend/docs/DEPLOYMENT.md` و `backend/docs/API_CONTRACT.md` آمده است.
