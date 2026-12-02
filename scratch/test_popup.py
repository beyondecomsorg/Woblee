from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        browser = p.chromium.launch(channel="chrome")
    except Exception:
        browser = p.chromium.launch(channel="msedge")

    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.goto("https://wobleedesigns.myshopify.com?preview_theme_id=189940301975", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(3500)

    page.fill("#wfo-name", "Test User")
    # Type letters + >10 digits
    page.type("#wfo-phone", "9182945474rfdrfdsadasdd")
    sanitized = page.input_value("#wfo-phone")
    print("Sanitized value:", sanitized)

    # Test invalid Indian number starting with 1
    page.fill("#wfo-phone", "1234567890")
    page.click("#wfo-submit-btn")
    err_visible = page.evaluate("!document.getElementById('wfo-error').hidden")
    err_text = page.inner_text("#wfo-error")
    print("Invalid start error:", err_visible, repr(err_text))

    # Test valid 10-digit Indian number
    page.route("https://script.google.com/**", lambda r: r.fulfill(status=200, body='{"result":"success"}'))
    page.fill("#wfo-phone", "9876543210")
    page.click("#wfo-submit-btn")
    page.wait_for_timeout(500)
    success_visible = page.evaluate("!document.getElementById('wfo-success-state').hidden")
    print("Valid submit success:", success_visible)

    browser.close()
