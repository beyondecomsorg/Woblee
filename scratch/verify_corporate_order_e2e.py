from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")

    logs = []
    requests = []
    navigations = []

    pg.on("console", lambda msg: logs.append(msg.text) if "Corporate order" in msg.text else None)
    pg.on("request", lambda req: requests.append({"url": req.url, "method": req.method}) if "script.google.com" in req.url else None)
    pg.on("framenavigated", lambda frame: navigations.append(frame.url) if frame == pg.main_frame else None)

    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector('[data-testid="customised-organisation-banner"]', timeout=15000)

    pg.click('[data-testid="customised-organisation-banner"] .org-banner-trigger')
    pg.wait_for_timeout(200)

    pg.fill('#corporate-order-form input[name="full_name"]', "Test Customer")
    pg.fill('#corporate-order-form input[name="organisation"]', "Test Organisation Pvt Ltd")
    pg.fill('#corporate-order-form input[name="email"]', "test@example.com")
    pg.fill('#corporate-order-form input[name="phone"]', "+91 98765 43210")
    pg.select_option('#corporate-order-form select[name="quantity"]', "101-250")
    pg.fill('#corporate-order-form textarea[name="customisation_details"]', "Logo placement on front, company colours, mixed sizes.")

    nav_before = len(navigations)
    pg.click('#corporate-order-form button[type="submit"]')
    submitting_text = pg.locator('#corporate-order-form button[type="submit"]').text_content().strip()
    pg.wait_for_selector('.org-form-status--success:not([hidden])', timeout=15000)

    ui = pg.evaluate("""() => {
        const root = document.querySelector('[data-testid="customised-organisation-banner"]');
        return {
            title: root.querySelector('.org-modal-title')?.textContent.trim(),
            subtitleHidden: root.querySelector('.org-modal-subtitle')?.hasAttribute('hidden'),
            fieldsHidden: root.querySelector('.org-form-fields')?.hasAttribute('hidden'),
            successText: root.querySelector('.org-form-status--success')?.textContent.trim(),
            btnTextAfter: root.querySelector('.org-submit-btn')?.textContent.trim(),
            btnDisabledAfter: root.querySelector('.org-submit-btn')?.disabled
        };
    }""")

    print("SUBMITTING TEXT:", submitting_text)
    print("LOGS:", logs)
    print("REQUESTS:", requests)
    print("EXTRA NAVIGATIONS:", len(navigations) - nav_before)
    print("UI:", ui)

    pg.close()
    b.close()
