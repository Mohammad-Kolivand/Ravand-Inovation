# روند نوآوری | Ravand Innovation

مخزن یکپارچه وب‌سایت شرکتی روند نوآوری؛ شامل بک‌اند Django REST Framework در ریشه و فرانت‌اند Next.js در پوشه frontend/.

## بخش‌های پروژه
| مسیر | مسئولیت |
|---|---|
| apps/ | اپلیکیشن‌های دامنه بک‌اند Django |
| config/ | تنظیمات و URLهای Django |
| docker/ | پیکربندی سرویس‌های زیرساختی |
| frontend/ | وب‌سایت فارسی Next.js و TypeScript |
| docs/API_CONTRACT.md | قرارداد API برای فرانت‌اند |
| docs/FRONTEND_GUIDE.md | راهنمای توسعه فرانت‌اند |
| docs/DEPLOYMENT.md | راهنمای استقرار و راه‌اندازی |

## فناوری‌ها
**Backend:** Python، Django 5.2، Django REST Framework، PostgreSQL، Redis، Celery، JWT/session authentication، OpenAPI و Docker Compose.

**Frontend:** Next.js 15، React 19، TypeScript strict، CSS اختصاصی، Vazirmatn و lucide-react.

## اجرای بک‌اند
```bash
cp .env.example .env
# مقادیر محرمانه و اتصال پایگاه داده را در .env تنظیم کنید
docker compose up --build -d
docker compose exec api python manage.py createsuperuser
```

## اجرای فرانت‌اند
```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```
سایت توسعه در http://localhost:3000 در دسترس است. آدرس API را در .env.local تنظیم کنید.

## مستندات
- [قرارداد API](docs/API_CONTRACT.md)
- [راهنمای فرانت‌اند](docs/FRONTEND_GUIDE.md)
- [راهنمای استقرار](docs/DEPLOYMENT.md)
- Swagger: /api/docs/
- OpenAPI schema: /api/schema/

## نکات پیش از انتشار
- سرویس پیامکی عمداً تنظیم نشده است؛ جریان OTP تا انتخاب و پیکربندی ارائه‌دهنده واقعی با HTTP 503 غیرفعال می‌ماند.
- متن اطلاعیه حریم خصوصی و سیاست نگهداری داده‌های تماس و استخدام باید توسط شرکت تأیید شود.
- فرانت‌اند فعلی نقطه شروع طراحی و پیاده‌سازی رابط عمومی است؛ اتصال همه صفحات و فرم‌ها به API و تکمیل پنل مدیریتی در مراحل بعد انجام می‌شود.
- استقرار عملیاتی، دامنه، HTTPS، فضای ذخیره‌سازی خصوصی، پایش و تست امنیتی باید در محیط مقصد انجام شوند.

## طراحی رابط
زبان رابط فارسی و جهت آن RTL است. رنگ‌های اصلی: #15173D، #270082، #7A0BC0 و #FA58B6. ساختار کد و شیوه توسعه در docs/FRONTEND_GUIDE.md توضیح داده شده است.
