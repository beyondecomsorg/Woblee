from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    reqs = []
    pg.route("**/script.google.com/**", lambda r: (reqs.append(r.request.url), r.fulfill(status=200, body="ok")))

    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector('[data-testid="customised-organisation-banner"]', timeout=15000)
    pg.click('[data-testid="customised-organisation-banner"] .org-banner-trigger')
    pg.wait_for_timeout(200)

    # Test repeated digits phone rejection
    pg.fill('#corporate-order-form input[name="full_name"]', "Balaji A")
    pg.fill('#corporate-order-form input[name="organisation"]', "Woblee")
    pg.fill('#corporate-order-form input[name="email"]', "balaji@example.com")
    pg.fill('#corporate-order-form input[name="phone"]', "11111111111111111111")
    pg.select_option('#corporate-order-form select[name="quantity"]', "101-250")
    pg.click('#corporate-order-form button[type="submit"]')
    pg.wait_for_timeout(200)

    err_phone = pg.locator('.org-form-status--error').text_content().strip()
    phone_val = pg.locator('#corporate-order-form input[name="phone"]').input_value()
    print("BAD PHONE:", {"err": err_phone, "phoneLen": len(phone_val), "reqs": len(reqs)})

    # Test valid phone
    pg.fill('#corporate-order-form input[name="phone"]', "+91 98765 43210")
    pg.click('#corporate-order-form button[type="submit"]')
    pg.wait_for_selector('.org-form-status--success:not([hidden])', timeout=10000)
    print("VALID SUBMIT:", {"reqs": len(reqs), "success": pg.locator('.org-form-status--success').text_content().strip()})

    pg.close()
    b.close()
