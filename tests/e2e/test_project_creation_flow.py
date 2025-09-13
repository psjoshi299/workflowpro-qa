import os
import re
import json
import time
import pytest
import requests
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright, expect, TimeoutError as PWTimeoutError

COMPANY1_HOST = os.getenv("TENANT1_HOST", "https://company1.workflowpro.com")
COMPANY2_HOST = os.getenv("TENANT2_HOST", "https://company2.workflowpro.com")
API_BASE_1 = os.getenv("API_BASE_1", urljoin(COMPANY1_HOST, "/api/v1/"))
API_BASE_2 = os.getenv("API_BASE_2", urljoin(COMPANY2_HOST, "/api/v1/"))

TENANT1_ID = os.getenv("TENANT1_ID", "company1")
TENANT2_ID = os.getenv("TENANT2_ID", "company2")

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@company1.com")
ADMIN_PASS = os.getenv("ADMIN_PASS", "password123")
USER2_EMAIL = os.getenv("USER2_EMAIL", "user@company2.com")
USER2_PASS = os.getenv("USER2_PASS", "password123")

BSTACK_USERNAME = os.getenv("BROWSERSTACK_USERNAME")
BSTACK_ACCESS_KEY = os.getenv("BROWSERSTACK_ACCESS_KEY")
BSTACK_BUILD = os.getenv("BROWSERSTACK_BUILD", "WFPro E2E")
BSTACK_PROJECT = os.getenv("BROWSERSTACK_PROJECT", "WorkFlow Pro")

DEFAULT_TIMEOUT = int(os.getenv("PW_TIMEOUT_MS", "30000"))


def get_token(api_base: str, email: str, password: str, tenant_id: str) -> str:
    url = urljoin(api_base, "auth/token")
    resp = requests.post(url, json={"email": email, "password": password},
                         headers={"X-Tenant-ID": tenant_id}, timeout=30)
    resp.raise_for_status()
    return resp.json()["access_token"]


def api_create_project(api_base: str, token: str, tenant_id: str, name: str, description: str, members=None):
    url = urljoin(api_base, "projects")
    payload = {"name": name, "description": description, "team_members": members or []}
    headers = {"Authorization": f"Bearer {token}", "X-Tenant-ID": tenant_id, "Content-Type": "application/json"}
    for attempt in range(3):
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        if resp.status_code < 500 and resp.status_code != 429:
            break
        time.sleep(2 * (attempt + 1))
    resp.raise_for_status()
    return resp.json()


def api_delete_project(api_base: str, token: str, tenant_id: str, proj_id: int):
    url = urljoin(api_base, f"projects/{proj_id}")
    headers = {"Authorization": f"Bearer {token}", "X-Tenant-ID": tenant_id}
    try:
        requests.delete(url, headers=headers, timeout=30)
    except Exception:
        pass


def web_login(page, host, email, password):
    page.goto(f"{host}/login", wait_until="domcontentloaded")
    email_field = page.get_by_label("Email")
    if email_field.count() == 0:
        email_field = page.locator("#email, input[name='email']").first
    pass_field = page.get_by_label("Password")
    if pass_field.count() == 0:
        pass_field = page.locator("#password, input[name='password']").first
    submit = page.get_by_role("button", name=re.compile("log\\s*in|sign\\s*in", re.I))
    if submit.count() == 0:
        submit = page.locator("#login-btn, [data-testid='login-btn']").first
    email_field.fill(email)
    pass_field.fill(password)
    submit.click()

    totp_secret = os.getenv("TOTP_SECRET")
    if totp_secret:
        try:
            otp_field = page.locator("[data-testid='otp-input'], input[name='otp'], #otp").first
            otp_field.wait_for(state="visible", timeout=3000)
            import pyotp
            otp = pyotp.TOTP(totp_secret).now()
            otp_field.fill(otp)
            page.get_by_role("button", name=re.compile("verify|continue", re.I)).click()
        except PWTimeoutError:
            pass

    expect(page).to_have_url(re.compile(r".*/dashboard"), timeout=DEFAULT_TIMEOUT)
    expect(page.locator("[data-testid='welcome-message'], .welcome-message").first).to_be_visible()


def web_assert_project_visible(page, name: str):
    if page.locator("[data-testid='nav-projects']").count() > 0:
        page.click("[data-testid='nav-projects']")
    if page.locator("[data-testid='project-search']").count() > 0:
        page.fill("[data-testid='project-search']", name)
    card = page.locator("[data-testid='project-card'], .project-card").filter(has_text=name).first
    card.wait_for(state="visible", timeout=DEFAULT_TIMEOUT)


def web_assert_project_not_visible(page, name: str):
    if page.locator("[data-testid='nav-projects']").count() > 0:
        page.click("[data-testid='nav-projects']")
    if page.locator("[data-testid='project-search']").count() > 0:
        page.fill("[data-testid='project-search']", name)
    page.wait_for_timeout(1000)
    assert page.locator("[data-testid='project-card'], .project-card").filter(has_text=name).count() == 0


def browserstack_connect_over_cdp(playwright, device_caps: dict):
    assert BSTACK_USERNAME and BSTACK_ACCESS_KEY, "BrowserStack creds not set."
    caps = {
        "browser": device_caps.get("browser", "chrome"),
        "os": device_caps.get("os", "android"),
        "device": device_caps.get("device", "Google Pixel 8"),
        "realMobile": "true",
        "name": device_caps.get("name", "Project Creation Mobile Check"),
        "build": os.getenv("BROWSERSTACK_BUILD", "WFPro E2E"),
        "project": os.getenv("BROWSERSTACK_PROJECT", "WorkFlow Pro"),
        "browserstack.username": BSTACK_USERNAME,
        "browserstack.accessKey": BSTACK_ACCESS_KEY,
        "browserstack.networkLogs": "true",
        "browserstack.console": "info",
    }
    ws_endpoint = f"wss://cdp.browserstack.com/playwright?caps={json.dumps(caps)}"
    # Connect via CDP
    browser = playwright.chromium.connect_over_cdp(ws_endpoint)
    return browser


@pytest.mark.e2e
def test_project_creation_flow(tmp_path):
    token1 = get_token(API_BASE_1, ADMIN_EMAIL, ADMIN_PASS, TENANT1_ID)
    project_name = f"Test Project {int(time.time())}"
    project_desc = "Created via API for E2E verification"
    project = api_create_project(API_BASE_1, token1, TENANT1_ID, project_name, project_desc, members=[])
    proj_id = project["id"]

    try:
        # 2) Desktop web (local)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1366, "height": 900})
            page = context.new_page()
            web_login(page, COMPANY1_HOST, ADMIN_EMAIL, ADMIN_PASS)
            web_assert_project_visible(page, project_name)
            context.close()
            browser.close()

        # 3) Mobile web (BrowserStack real device)
        with sync_playwright() as p:
            browser = browserstack_connect_over_cdp(p, {"device": "Google Pixel 8", "os": "android", "browser": "chrome"})
            context = browser.new_context()
            page = context.new_page()
            web_login(page, COMPANY1_HOST, ADMIN_EMAIL, ADMIN_PASS)
            web_assert_project_visible(page, project_name)
            context.close()
            browser.close()

        # 4) Isolation check (other tenant must not see it)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            page = context.new_page()
            web_login(page, COMPANY2_HOST, USER2_EMAIL, USER2_PASS)
            web_assert_project_not_visible(page, project_name)
            context.close()
            browser.close()

    finally:
        api_delete_project(API_BASE_1, token1, TENANT1_ID, proj_id)
