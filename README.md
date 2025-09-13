# WorkFlow Pro — QA Automation Submission

**Author:** Pranav Joshi  
**Date:** 2025-09-13 20:15

This repository contains:
- **Submission document** with answers to all 3 parts (flakiness fixes, framework design, API+UI integration test)
- **Automated tests** (pytest + Playwright + requests) for web and API, plus BrowserStack mobile-web integration example
- **Test plan**, **framework design**, **assumptions**, and **setup instructions**
- **Sample configs**, **test data**, **CI workflow**, and **report placeholders**

## Quick Start

### 1) Python environment
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install
```

### 2) Environment variables
Copy `.env.example` to `.env` and fill real values (or export via shell/CI):
```
BASE_URL=https://app.workflowpro.com
TENANT1_HOST=https://company1.workflowpro.com
TENANT2_HOST=https://company2.workflowpro.com

TENANT1_ID=company1
TENANT2_ID=company2

ADMIN_EMAIL=admin@company1.com
ADMIN_PASS=password123

USER2_EMAIL=user@company2.com
USER2_PASS=password123

# Optional for 2FA (TOTP)
TOTP_SECRET=JBSWY3DPEHPK3PXP

# BrowserStack (for mobile web)
BROWSERSTACK_USERNAME=your_username
BROWSERSTACK_ACCESS_KEY=your_access_key
BROWSERSTACK_BUILD=WFPro E2E
BROWSERSTACK_PROJECT=WorkFlow Pro
```

### 3) Run tests
**Web auth + tenant isolation (Part 1 fixes):**
```bash
pytest -q tests/web/test_auth_and_tenant.py
```

**End-to-end API + UI + Mobile (Part 3):**
```bash
pytest -q -m e2e tests/e2e/test_project_creation_flow.py
```

Generate **JUnit XML** + **Allure** (if installed):
```bash
pytest --junitxml=reports/junit.xml --alluredir=reports/allure
```

### 4) CI
A sample GitHub Actions workflow is in `.github/workflows/ci.yml`.  
Configure repo secrets: `BROWSERSTACK_USERNAME`, `BROWSERSTACK_ACCESS_KEY`, and any tenant creds.

---

## Repo Map
```
workflowpro-qa/
├─ README.md
├─ requirements.txt
├─ pytest.ini
├─ .env.example
├─ TEST_PLAN.md
├─ docs/
│  ├─ Submission.md
│  ├─ FrameworkDesign.md
│  ├─ Assumptions.md
├─ config/
│  ├─ default.yaml
│  ├─ staging.yaml
│  ├─ prod.yaml
│  ├─ browsers.yaml
│  ├─ tenants.yaml
│  └─ users.yaml
├─ framework/
│  ├─ fixtures/
│  │  └─ placeholder.txt
│  ├─ pages/
│  │  └─ placeholder.txt
│  ├─ api/
│  │  └─ placeholder.txt
│  └─ utils/
│     └─ placeholder.txt
├─ tests/
│  ├─ web/
│  │  └─ test_auth_and_tenant.py
│  └─ e2e/
│     └─ test_project_creation_flow.py
├─ testdata/
│  └─ projects.json
├─ reports/
│  ├─ README.md
│  └─ junit.sample.xml
└─ .github/
   └─ workflows/
      └─ ci.yml
```
