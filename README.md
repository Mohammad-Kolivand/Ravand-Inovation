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

API: http://localhost:8000  
Swagger: http://localhost:8000/api/docs/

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

## وضعیت توسعه و آماده‌سازی

در این مرحله تمرکز روی اجرای محلی بک‌اند، تکمیل APIها، اتصال و تست فرانت‌اند است. استقرار روی سرور خود پروژه در مرحله‌ای جداگانه و پس از پایان توسعه انجام می‌شود.

برای راه‌اندازی محلی و قرارداد API به `backend/docs/DEPLOYMENT.md` و `backend/docs/API_CONTRACT.md` مراجعه کنید. هیچ سرویس میزبانی خارجی در روند توسعه الزامی نیست و هیچ secret یا رمز عبوری نباید وارد Git شود.
