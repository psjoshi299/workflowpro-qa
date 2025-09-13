# Framework Design — Overview

## Goals
- Modular, maintainable automation with clear separation (Pages/API/Utils/Fixtures)
- Multi-tenant + multi-env config
- Cross‑browser/device via matrix (local + BrowserStack)

## Structure
```
framework/
  pages/           # Page Objects
  api/             # API clients
  utils/           # config, waits, data factory, otp
  fixtures/        # browser/context/auth/data fixtures
tests/
  web/             # web UI tests
  e2e/             # cross-layer integration tests
  api/             # pure API tests (future)
config/
  *.yaml           # env/tenant/browser/user configs
```

## Key Patterns
- **Config**: YAML + env vars; pydantic schemas (future enhancement)
- **Selectors**: prefer `data-testid`, fallback to roles/labels
- **Waits**: `expect(...).to_have_url`, `locator.wait_for(...)`
- **Data**: factory for unique names; teardown in `finally` or fixture `yield`
- **Reporting**: JUnit + Allure; attach Playwright traces/screenshots
- **Parallel**: xdist for API/unit; capped concurrency for UI

## Missing Requirements to Confirm
- 2FA flow and TOTP secrets
- Role permission matrix
- Tenant header/subdomain contract
- Data reset cadence
- Device/browser coverage budget
