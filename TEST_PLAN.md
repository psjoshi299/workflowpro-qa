# Test Plan — WorkFlow Pro (Multi‑Tenant B2B SaaS)

## 1. Objectives
- Validate critical flows (Auth, Projects) across **tenants**, **roles**, and **platforms** (desktop/mobile).
- Prove **tenant isolation** and **RBAC** are enforced.
- Provide stable, debuggable automation for CI/CD with actionable reports.

## 2. Scope
### In Scope
- Web UI (Chrome/Firefox/WebKit) critical flows
- Mobile web (limited real devices via BrowserStack) smoke
- API validation (Auth, Projects CRUD)
- Integration: API-created data visible in UI
- Negative: Cross‑tenant isolation

### Out of Scope (initial)
- Native mobile app coverage (unless provided)
- Performance and load testing (separate plan)
- Full accessibility audit (tracked separately)

## 3. Test Types
- **Smoke**: login, dashboard load, projects visible
- **Regression**: projects CRUD, filters, search
- **Security (functional)**: unauthorized access across tenants
- **Integration**: API↔UI flow (create via API, assert via UI)
- **Compatibility**: Browsers + selected mobile devices

## 4. Environments
- **Staging** (primary), **Prod-like** (sanity only)
- Tenants: `company1`, `company2` (isolated data sets)

## 5. Data
- Dedicated test users per role/tenant
- DataFactory generates unique entity names
- Cleanup via API `DELETE` or scheduled janitor job

## 6. Entry/Exit Criteria
**Entry**: Env healthy, credentials valid, BrowserStack quota ok  
**Exit**: Smoke green, no P0/P1 regressions, reports published

## 7. Risks & Mitigation
- 2FA breaks CI → use TOTP seeds or bypass in lower envs
- Flaky selectors → adopt `data-testid`
- Slow CI → raise timeouts, use explicit waits, optimize matrix
- Shared staging data → unique names + cleanup

## 8. Tooling
- pytest, Playwright, requests, (optional) Allure, JUnit XML
- BrowserStack for devices
- GitHub Actions CI (sample provided)

## 9. Reporting
- JUnit XML for CI gates
- Allure results with traces/screenshots for triage
