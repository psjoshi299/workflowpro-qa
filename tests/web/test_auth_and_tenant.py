import os
import re
import time
import pytest
from playwright.sync_api import Page, expect, TimeoutError as PWTimeoutError

BASE_URL = os.getenv("BASE_URL", "https://app.workflowpro.com")
TENANT1_HOST = os.getenv("TENANT1_HOST", BASE_URL)
TENANT2_HOST = os.getenv("TENANT2_HOST", BASE_URL)

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@company1.com")
ADMIN_PASS = os.getenv("ADMIN_PASS", "password123")
USER2_EMAIL = os.getenv("USER2_EMAIL", "user@company2.com")
USER2_PASS = os.getenv("USER2_PASS", "password123")

TOTP_SECRET = os.getenv("TOTP_SECRET")

DEFAULT_TIMEOUT = int(os.getenv("PW_TIMEOUT_MS", "30000"))


def current_otp(secret: str) -> str:
    import pyotp
    return pyotp.TOTP(secret).now()


def handle_optional_2fa(page: Page, timeout_ms: int = 5000):
    two_fa_locators = [
        "[data-testid='otp-input']",
        "input[name='otp']",
        "#otp",
        "input[autocomplete='one-time-code']",
    ]
    for sel in two_fa_locators:
        try:
            page.locator(sel).wait_for(state="visible", timeout=timeout_ms)
            if not TOTP_SECRET:
                pytest.skip("2FA challenge appeared but TOTP_SECRET is not configured.")
            otp = current_otp(TOTP_SECRET)
            page.fill(sel, otp)
            submit_candidates = [
                "[data-testid='otp-submit']",
                "button:has-text('Verify')",
                "button:has-text('Continue')",
                "#verify-otp",
            ]
            for btn in submit_candidates:
                if page.locator(btn).count() > 0:
                    page.click(btn)
                    break
            page.wait_for_load_state("domcontentloaded", timeout=DEFAULT_TIMEOUT)
            break
        except PWTimeoutError:
            continue


def login(page: Page, host: str, email: str, password: str):
    page.set_default_timeout(DEFAULT_TIMEOUT)
    page.goto(f"{host}/login", wait_until="domcontentloaded")

    email_field = page.get_by_label("Email", exact=False)
    if email_field.count() == 0:
        email_field = page.locator("#email, input[name='email']").first
    pass_field = page.get_by_label("Password", exact=False)
    if pass_field.count() == 0:
        pass_field = page.locator("#password, input[name='password']").first
    login_button = page.get_by_role("button", name=re.compile("log\\s*in|sign\\s*in", re.I))
    if login_button.count() == 0:
        login_button = page.locator("#login-btn, [data-testid='login-btn']").first

    email_field.fill(email)
    pass_field.fill(password)
    login_button.click()

    handle_optional_2fa(page)

    expect(page).to_have_url(re.compile(r".*/dashboard(\?.*)?$"), timeout=DEFAULT_TIMEOUT)
    post_login_marker = page.locator("[data-testid='welcome-message'], .welcome-message").first
    post_login_marker.wait_for(state="visible", timeout=DEFAULT_TIMEOUT)


@pytest.mark.flaky(reruns=1)
def test_user_login(page: Page):
    login(page, TENANT1_HOST, ADMIN_EMAIL, ADMIN_PASS)


def wait_for_projects_loaded(page: Page):
    candidates = [
        ".project-card",
        "[data-testid='project-card']",
        "[data-testid='empty-projects']",
    ]
    deadline = time.time() + (DEFAULT_TIMEOUT / 1000.0)
    while time.time() < deadline:
        for sel in candidates:
            if page.locator(sel).count() > 0:
                return
        page.wait_for_timeout(200)
    raise AssertionError("Projects did not load within timeout.")


def all_projects_texts(page: Page):
    cards = page.locator("[data-testid='project-card'], .project-card")
    count = cards.count()
    texts = []
    for i in range(count):
        text = cards.nth(i).inner_text(timeout=DEFAULT_TIMEOUT).strip()
        if text:
            texts.append(text)
    return texts


def test_multi_tenant_access(page: Page):
    login(page, TENANT2_HOST, USER2_EMAIL, USER2_PASS)

    if page.locator("[data-testid='nav-projects']").count() > 0:
        page.click("[data-testid='nav-projects']")

    wait_for_projects_loaded(page)

    texts = all_projects_texts(page)
    assert any("Company2" in t for t in texts), "Expected to see Company2 projects."
    assert not any("Company1" in t for t in texts), "Found Company1 data in Company2 tenant!"
