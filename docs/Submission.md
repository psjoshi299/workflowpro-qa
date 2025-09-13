# Submission — B2B SaaS Platform Testing (WorkFlow Pro)

## Part 1 — Debugging Flaky Test Code

### Flakiness issues identified
1. **No deterministic waits** after clicking login; immediate URL equality checks; `.is_visible()` used without awaiting visibility.
2. **2FA not handled** — OTP screen may appear for some users.
3. **Brittle selectors** — rely on CSS IDs/classes which can differ across tenants/responsive layouts.
4. **Lazy/dynamic loading** on dashboard and projects unaccounted for (no waits for cards/skeletons to finish).
5. **Exact URL equality** — redirects, query params, and trailing slashes cause spurious failures.
6. **Tenant context confusion** — logging in on shared host vs per-tenant host; assumptions baked into assertions.
7. **Static snapshot of elements** — `.all()` before items render; missing subsequent items.
8. **No tracing/logging/retries** — nothing to debug when CI flakes.
9. **Environment differences** — headless, smaller viewports, slower CPU/IO -> hydration delays.
10. **3rd-party IdP variability** — external redirects or captchas vary run-to-run.

### Why CI/CD sees this more
- Slower, shared runners with throttled CPU/GPU; cold caches; headless mode.
- Network variability, parallel runs, and different browser matrices/viewport sizes.
- Competing tenants/users in shared staging.

### Fixed and hardened tests
- Stable waits with `expect(...).to_have_url(regex)` and `locator.wait_for(state="visible")`.
- Optional TOTP path for 2FA.
- Prefer `data-testid` selectors; fall back to accessible roles/labels.
- Positive + negative assertions for tenant isolation.
- Hooks for traces/reports via pytest options.

See: `tests/web/test_auth_and_tenant.py`.

---

## Part 2 — Test Framework Design

### Structure & key components
- **Pages/API clients/utils/fixtures** separation for maintainability.
- **Typed config** (YAML + env) via CLI flags for env/tenant/browser/device.
- **Test data factories** generate unique names; cleanup utilities to avoid pollution.
- **Reporting**: JUnit + (optional) Allure; always capture Playwright traces/screenshots on failure.
- **Parallelism**: sensible limits; split smoke (PR) vs matrix (nightly).

Detailed design: `docs/FrameworkDesign.md`.

### Configuration management
- `config/*.yaml` + environment variables; tenants/users/browsers as separate YAMLs.
- Secrets only via env/CI secrets.
- Higher timeouts in CI; API retries with backoff.

### Missing requirements / questions
- 2FA bypass vs TOTP routing for test users.
- Exact RBAC permissions and datasets per role.
- Tenant isolation model (subdomain vs header).
- Data reset/seeding policies for lower envs.
- Stable `data-testid` commitment in UI.
- Mobile coverage scope (PWA vs native).

See: `docs/Assumptions.md` for the explicit list I used.

---

## Part 3 — API + UI Integration Test

### Business flow
1. **API**: obtain token → create project (`POST /api/v1/projects` with `Authorization` + `X-Tenant-ID`).
2. **Web UI (desktop)**: login → verify project card visible.
3. **Mobile (BrowserStack)**: login → verify project card visible in mobile web.
4. **Security**: login to other tenant → verify project **not** visible.

### Strategy
- Unique project names ensure test isolation; `finally` cleanup to avoid tenant pollution.
- Deterministic waits on navigation and project list.
- API retries for transient failures; explicit tenant headers.
- Mobile via BrowserStack CDP endpoint (real device), configurable via env.

See: `tests/e2e/test_project_creation_flow.py`.

---

## Tooling & Execution

- Install via `requirements.txt` then `python -m playwright install`.
- Set env vars (`.env` or CI secrets).
- Run smoke vs full suites; publish JUnit/Allure + Playwright traces.
- Example CI workflow: `.github/workflows/ci.yml`.

---

## Reasoning for technical decisions
- **Playwright** chosen for cross-browser reliability and rich assertions.
- **`data-testid`** recommendation reduces selector brittleness across tenants and responsive breakpoints.
- **Config layering** allows easy env/tenant switching and CI matrices.
- **API-first creation** makes setup faster and deterministic; UI validates end-user correctness.
- **Separate smoke/nightly** balances signal, cost, and device/browser coverage.
- **Backoff/retry** focuses on infra noise without masking real bugs.

---

## Assumptions
- Lower environments with seeded test tenants and accounts exist.
- TOTP secret available (or 2FA bypass) for automated users.
- Token endpoint present and project delete available for cleanup.
- BrowserStack account is available with sufficient concurrency.
- Product team can add stable `data-testid` hooks where missing.
