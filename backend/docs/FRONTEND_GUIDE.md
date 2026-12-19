# وضعیت فرانت‌اند Ravand

پوشه frontend/ عمداً خالی نگه داشته شده است. فرانت‌اند قبلی مبنای توسعه نیست و قرار است بعداً از صفر و مرحله‌به‌مرحله ساخته شود.

هنگام شروع توسعه، قرارداد API در API_CONTRACT.md و مستندات Swagger در /api/docs/ مرجع اتصال خواهند بود.

## قرارداد احراز هویت

- ساخت حساب با نام کاربری، ایمیل و رمز عبور از مسیر POST /api/v1/auth/register/ انجام می‌شود.
- ورود با نام کاربری و رمز عبور از مسیر POST /api/v1/auth/login/ انجام می‌شود.
- ثبت‌نام ایمیلی است و حساب تا زمان تأیید ایمیل امکان ورود ندارد؛ محدودیت نرخ ۵ درخواست در ساعت برای هر IP اعمال می‌شود.
- ابتدا برای دریافت CSRF از GET /api/v1/auth/csrf/ استفاده کنید.
- برای درخواست‌های تغییردهنده، کوکی نشست را نگه دارید و هدر X-CSRFToken را ارسال کنید.
- خروج از نشست از مسیر POST /api/v1/auth/logout/ انجام می‌شود.
- از ذخیره access token در localStorage خودداری کنید.

## درخواست استخدام

درخواست استخدام نیازمند حساب کاربری واردشده است، اما تأیید شماره تلفن ندارد. فرم باید phone_number متقاضی را به‌عنوان اطلاعات تماس همراه فایل PDF، رضایت‌نامه و نسخه اطلاعیه حریم خصوصی ارسال کند.

## محدودیت‌های فعلی

- هیچ سرویس پیامکی، OTP یا ورود با شماره تلفن وجود ندارد.
- پنل مدیریتی فرانت‌اند هنوز ساخته نشده است.
- متن نهایی حریم خصوصی و محتوای واقعی شرکت باید از سوی شرکت تأیید شود.


## Email-based account flows

Registration is email-based. After `POST /api/v1/auth/register/`, show a message asking the user to check their inbox. The email link opens the frontend verification page with `uid` and `token` query parameters; POST both values to `/api/v1/auth/email/verify/`. Provide a resend action using `POST /api/v1/auth/email/resend-verification/`.

Password recovery uses `POST /api/v1/auth/password/reset/` with the account email, followed by a frontend reset page that POSTs `uid`, `token`, and `new_password` to `/api/v1/auth/password/reset/confirm/`. Do not reveal whether an email address belongs to an account.

## Applicant and employer portal

Applicants can list their applications at `GET /api/v1/careers/my-applications/` and retrieve an individual application at `GET /api/v1/careers/my-applications/{id}/`.

Users with the Employer role can manage only their own job postings and applications:
- `/api/v1/careers/employer/dashboard/`
- `/api/v1/careers/employer/jobs/`
- `/api/v1/careers/employer/jobs/{slug}/`
- `/api/v1/careers/employer/applications/`
- `/api/v1/careers/employer/applications/{id}/`

Public job listings support filtering by employment_type, department and location, plus text search and ordering.
