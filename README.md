# Ravand Innovation

Ravand is a corporate technology and infrastructure company website. The public website introduces the company, its six activity domains, products and solutions, publishes technology articles, and presents career opportunities. Recruitment is one part of the site—not its primary identity.

## Business domains

1. Technology Equipment & Infrastructure
2. Licenses & Software Solutions
3. Technical Services
4. Technology Consulting & Solutions
5. Permits & Regulatory Services
6. Custom Software Development

Each activity-domain page includes a consultation request form. The selected domain is saved with the request and routed to the HR workspace.

## Application structure

- `backend/`: Django REST API, authentication, product/catalog APIs, recruitment, consultation requests, articles, SEO and role permissions.
- `frontend/`: Next.js App Router, TypeScript, Persian RTL corporate website and role-specific workspaces.

## Roles and access boundaries

| Role | Scope |
| --- | --- |
| Public visitor | Public company, product, domain, article and career pages |
| Registered user | Own account and own recruitment applications |
| Content Admin | Products, articles and public content/SEO |
| HR Manager | Job postings, applications/resumes and consultation requests |
| Director | Full access to every system area, users, content, HR and system status |

There are three staff roles plus the ordinary registered-user role. The Director is the only staff role with global access. Panel routes are not linked from public navigation, private routes are marked no-index, and backend API permissions enforce the same boundaries independently of the frontend.

## Public website routes

- `/`, `/about`
- `/areas` and `/areas/<domain-slug>`
- `/products` and `/products/<slug>`
- `/articles` and `/articles/<slug>`
- `/jobs` and `/jobs/<slug>`
- `/contact`, `/privacy`

## Private workspaces

- `/dashboard`: registered user account and application tracking
- `/admin`: Content Admin workspace
- `/hr`: recruitment and consultation workflow
- `/director`: global management workspace

## API additions

- `GET/POST /api/v1/articles/`
- `GET/PATCH/DELETE /api/v1/articles/<slug>/`
- `POST /api/v1/contact/consultations/`
- `GET /api/v1/contact/hr/consultations/`
- `GET/PATCH /api/v1/contact/hr/consultations/<uuid>/`

The consultation endpoint accepts one of the six domain identifiers. HR can access only consultation and recruitment workflows; general contact messages and user administration remain Director-only.

## Local development

Backend:

```bash
cd backend
cp .env.example .env
docker compose up --build -d
```

Frontend:

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Set `NEXT_PUBLIC_API_URL` to the backend origin and `NEXT_PUBLIC_SITE_URL` to the public site origin for canonical metadata and sitemap generation.

## Deployment

Deployment is intentionally out of scope while implementation and review continue. The intended target is the project's own server. Before release, configure the production domain, TLS, SMTP, CORS/CSRF trusted origins, private media storage, backups, restore procedures, and the final privacy/data-retention policy on that server.


## Account security and email verification

- Public registration creates an ordinary account only. The account cannot sign in until its email address is verified.
- Email verification, resend-verification, and password-reset endpoints are implemented under `/api/v1/auth/`.
- In local development, the default console email backend prints verification messages in the Django server terminal. This is for development only; it does not deliver email to an inbox.
- To deliver real email, configure these values in the backend `.env` file using credentials from your SMTP provider:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.your-provider.example
EMAIL_PORT=587
EMAIL_HOST_USER=your-smtp-username
EMAIL_HOST_PASSWORD=your-smtp-password
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=Ravand <noreply@your-domain.example>
EMAIL_VERIFICATION_URL=https://your-domain.example/verify-email
PASSWORD_RESET_URL=https://your-domain.example/reset-password
```

Keep SMTP credentials private and never commit the real `.env` file. For Gmail, use an app password where supported rather than an account sign-in password. For production, use a verified sender/domain and TLS.

- Organization accounts require a first-login password change. The password policy is enforced by Django on the backend and displayed in the account form.
- Workspaces are role-isolated: Director, Content Admin, HR Manager, and ordinary users are routed to their own workspace. No account-switching or impersonation feature is provided. Director-only management screens live under `/director/`.
