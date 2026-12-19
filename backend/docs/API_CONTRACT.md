# Ravand API contract for the Next.js frontend

Base URL (local): `http://127.0.0.1:8000`

API version prefix: `/api/v1/`

The generated OpenAPI document is available at `/api/schema/`; Swagger UI is at `/api/docs/`.

## Authentication

The backend uses username/email/password authentication. There is no OTP, SMS gateway, or account phone verification. Public registration creates an unverified account; the user must verify the email address before login.

### Session login

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register/` | Public username/email/password registration; limited to 5 requests per hour per IP |
| GET | `/api/v1/auth/csrf/` | Set CSRF cookie and return CSRF token |
| POST | `/api/v1/auth/login/` | Username or email + password login; establishes a session and returns JWT tokens |
| POST | `/api/v1/auth/logout/` | End the current browser session and rotate CSRF token |
| POST | `/api/v1/auth/token/logout/` | Blacklist a refresh token (JWT flow) |
| POST | `/api/v1/auth/token/refresh/` | Rotate refresh token and receive a new access token |
| POST | `/api/v1/auth/token/verify/` | Validate token |
| GET/PATCH | `/api/v1/auth/profile/` | Read/update current profile |
| POST | `/api/v1/auth/change-password/` | Change current password |
| GET/POST | `/api/v1/auth/users/` | List users / create user with roles (Administrator) |
| GET/PATCH/PUT/DELETE | `/api/v1/auth/users/{uuid}/` | Read/update/deactivate a user (Administrator) |

For browser requests using session authentication:
1. Request `GET /api/v1/auth/csrf/` first.
2. Keep the session and CSRF cookies between requests.
3. Send `credentials: "include"` from the browser.
4. Send the returned token in `X-CSRFToken` for unsafe requests, including login and logout.
5. In local development, use the configured local HTTP origins. On the final server, use HTTPS and exact CORS/CSRF origins.

For JWT requests use `Authorization: Bearer <access-token>`. Do not store access tokens in browser local storage; prefer a Next.js server-side/BFF boundary for privileged operations.

User management returns assigned Ravand roles. User deletion is implemented as account deactivation so related application/audit records remain intact. Role assignment never grants Django staff or superuser flags.

## Administrator dashboard

| Method | Path | Access |
|---|---|---|
| GET | `/api/v1/dashboard/` | Administrator only; aggregate content/user/careers/contact/media counts and the latest 10 audit events |

## Public corporate website endpoints

| Resource | Collection / public endpoint | Detail endpoint |
|---|---|---|
| Products | `GET /api/v1/products/` | `GET /api/v1/products/{slug}/` |
| Equipment | `GET /api/v1/equipment/` | `GET /api/v1/equipment/{slug}/` |
| Equipment categories | `GET /api/v1/equipment/categories/` | `GET /api/v1/equipment/categories/{slug}/` |
| Solutions | `GET /api/v1/solutions/` | `GET /api/v1/solutions/{slug}/` |
| Licenses | `GET /api/v1/licenses/` | `GET /api/v1/licenses/{slug}/` |
| Services | `GET /api/v1/services/` | `GET /api/v1/services/{slug}/` |
| Software | `GET /api/v1/software/` | `GET /api/v1/software/{slug}/` |
| Pages | `GET /api/v1/pages/` | `GET /api/v1/pages/{slug}/` |
| Page sections | `GET /api/v1/pages/sections/` | `GET /api/v1/pages/sections/{uuid}/` |
| Tags | `GET /api/v1/tags/` | `GET /api/v1/tags/{id}/` |
| Site settings | `GET /api/v1/settings/public/` | — |

Public content queries return published/active records. Content managers can create, update, publish, archive, and delete records according to their assigned role. Query filters, search fields, and ordering fields are defined in the OpenAPI schema.

## Contact form

| Method | Path | Access |
|---|---|---|
| GET | `/api/v1/contact/privacy-notice-version/` | Public |
| POST | `/api/v1/contact/messages/` | Public, 5 submissions/hour |
| GET | `/api/v1/contact/admin/messages/` | Support Manager / Administrator |
| GET/PATCH | `/api/v1/contact/admin/messages/{uuid}/` | Support Manager / Administrator |

The public request is JSON and accepts `name`, `email`, optional `phone_number`, `subject`, `message`, `privacy_consent`, and `privacy_notice_version`. Admin endpoints support filtering by `status`, searching, pagination, and status/internal-note updates. Public callers cannot list or retrieve submitted messages.

## Careers

| Method | Path | Access |
|---|---|---|
| GET | `/api/v1/careers/privacy-notice-version/` | Public |
| GET | `/api/v1/careers/jobs/` | Public |
| GET | `/api/v1/careers/jobs/{slug}/` | Public |
| POST | `/api/v1/careers/jobs/{slug}/apply/` | Authenticated account |
| GET | `/api/v1/careers/my-applications/` | Applicant's own records |
| GET | `/api/v1/careers/admin/dashboard/` | HR Manager / Administrator |
| GET/POST | `/api/v1/careers/admin/jobs/` | HR Manager / Administrator |
| GET/PUT/PATCH/DELETE | `/api/v1/careers/admin/jobs/{slug}/` | HR Manager / Administrator |
| GET | `/api/v1/careers/admin/applications/` | HR Manager / Administrator |
| GET/PATCH | `/api/v1/careers/admin/applications/{uuid}/` | HR Manager / Administrator |
| GET | `/api/v1/careers/admin/applications/{uuid}/resume/` | HR Manager / Administrator, after clean scan |

Applications use `multipart/form-data`: `full_name`, `phone_number`, optional `email`, optional `cover_letter`, PDF `resume`, `privacy_consent=true`, and the current `privacy_notice_version`. Maximum resume size is 5 MB. Resume downloads are private and require a successful malware scan.

## Content management endpoints

The following endpoints require the relevant management role and are not public:

- Media library: `/api/v1/media/` and `/api/v1/media/{uuid}/` (Administrator, Content Manager, or Product Manager).
- SEO settings: `/api/v1/seo/` and `/api/v1/seo/{uuid}/` (SEO Manager / Administrator).
- Site settings: `/api/v1/settings/` and `/api/v1/settings/{uuid}/` (Administrator).
- Audit log: `GET /api/v1/audit-logs/` and `GET /api/v1/audit-logs/{uuid}/` (staff/superuser).
- Tags and all corporate content resources also expose privileged create/update/delete operations through their collection/detail endpoints.

## Pagination, search, filters, ordering

Where a view is paginated, use:
- `page`: page number.
- `page_size`: requested page size (maximum 100).
- `search`: text search on the fields listed in OpenAPI.
- `ordering`: allowed ordering field; prefix with `-` for descending.
- Resource-specific filters are listed in the OpenAPI schema.

Paginated responses use:
```json
{
  "success": true,
  "data": {
    "count": 0,
    "total_pages": 0,
    "current_page": 1,
    "next": null,
    "previous": null,
    "results": []
  }
}
```

Validation and permission errors are wrapped in the common error envelope with `success: false`, `message`, and `errors`. Some legacy non-paginated success endpoints still return their serializer data directly; follow each OpenAPI response schema rather than assuming every success response has the same envelope.

## Final-server integration checklist

- Set exact `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` for the Next.js origin.
- Set `DJANGO_DEBUG=False`, a unique secret key, secure database credentials, allowed hosts, and HTTPS.
- Approve and publish the actual privacy notice text and retention policy for contact messages and job applications.
- Validate PostgreSQL, Redis, ClamAV, object storage (if used), backup/restore, and health checks on the project's own server.
- Run an independent security review before public launch.

This contract describes the endpoints currently implemented in the Django backend. The Next.js frontend is maintained in the frontend/ directory of this same repository; see FRONTEND_GUIDE.md for its setup and integration notes.


## Email authentication

- `POST /api/v1/auth/register/`: create an account using username, email, password and password_confirm. The account must verify its email before login.
- `POST /api/v1/auth/email/verify/`: accepts `uid` and `token` from the email link.
- `POST /api/v1/auth/email/resend-verification/`: accepts an email address and returns a generic response.
- `POST /api/v1/auth/password/reset/`: accepts an email address and sends reset instructions when an eligible account exists.
- `POST /api/v1/auth/password/reset/confirm/`: accepts `uid`, `token` and `new_password`.
- `POST /api/v1/auth/login/`: unverified email addresses are rejected.

The backend must configure `EMAIL_VERIFICATION_URL` and `PASSWORD_RESET_URL` to the frontend's verification and password-reset pages. Those pages read the query parameters and POST them to the corresponding API endpoints. During local development, the console email backend prints the generated links to the API logs.


## Employer and HR additions

- `GET /api/v1/careers/employer/applications/{id}/resume/`: downloads a resume only when its malware scan is clean and the application belongs to the employer's own job. The response is private and non-cacheable.
- `GET /api/v1/careers/admin/applications/export/`: HR/Admin-only CSV export. Optional filters: `status` and `job`.
- `PATCH /api/v1/careers/employer/applications/{id}/` and `PATCH /api/v1/careers/admin/applications/{id}/`: accept permitted status transitions and an internal note. A status change triggers an email notification to the applicant contact address.
- `PATCH /api/v1/careers/employer/jobs/{slug}/`: update an employer-owned job posting. `DELETE` archives the posting rather than deleting it.
- `GET /api/v1/careers/employer/dashboard/`: counts only jobs and applications owned by the authenticated employer.

## User administration

- `GET /api/v1/auth/users/`: Administrator-only paginated user list.
- `POST /api/v1/auth/users/`: create a user, assign roles, require a password change and send an email verification link.
- `PATCH /api/v1/auth/users/{id}/`: update user details, role assignment or active status. Changing an email address resets its verification state and sends a new verification email.
- `DELETE /api/v1/auth/users/{id}/`: deactivate the user; it does not physically delete the account.
