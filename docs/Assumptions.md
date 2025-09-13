# Assumptions

- Staging env exposes:
  - `POST /api/v1/auth/token` for access tokens
  - `POST /api/v1/projects` and `DELETE /api/v1/projects/{id}`
- Tenancy requires `X-Tenant-ID` header; web uses tenant subdomains
- Test users per tenant/role are available and stable
- TOTP secrets can be used for 2FA in automation (or bypassed in lower envs)
- BrowserStack org has Playwright CDP access
- Product team will add `data-testid` attributes for critical elements when missing
