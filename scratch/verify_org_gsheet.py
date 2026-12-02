from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")

    captured = []
    def handle_route(route):
        req = route.request
        captured.append({"url": req.url, "method": req.method, "post_data": req.post_data})
        route.fulfill(status=200, body="ok")

    pg.route("**/script.google.com/**", handle_route)
    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector('[data-testid="customised-organisation-banner"]', timeout=15000)

    pg.click('[data-testid="customised-organisation-banner"] .org-banner-trigger')
    pg.wait_for_timeout(200)

    pg.fill('#customised-org-banner-template--28539741601943__customised_organisation_banner input[name="Full Name"]', "Test User")
    pg.fill('#customised-org-banner-template--28539741601943__customised_organisation_banner input[name="Organisation / Company"]', "Acme Corp")
    pg.fill('#customised-org-banner-template--28539741601943__customised_organisation_banner input[name="Email"]', "test@acme.com")
    pg.fill('#customised-org-banner-template--28539741601943__customised_organisation_banner input[name="Phone Number"]', "+91 9876543210")
    pg.select_option('#customised-org-banner-template--28539741601943__customised_organisation_banner select[name="Estimated Quantity"]', "50 - 100 T-Shirts")
    pg.fill('#customised-org-banner-template--28539741601943__customised_organisation_banner textarea[name="Customisation Details"]', "Front logo + back print")

    pg.click('#customised-org-banner-template--28539741601943__customised_organisation_banner button[type="submit"]')
    pg.wait_for_timeout(600)

    ui = pg.evaluate("""() => {
        const root = document.querySelector('[data-testid="customised-organisation-banner"]');
        return {
            title: root.querySelector('.org-modal-title')?.textContent.trim(),
            subtitleHidden: root.querySelector('.org-modal-subtitle')?.hasAttribute('hidden'),
            fieldsHidden: root.querySelector('.org-form-fields')?.hasAttribute('hidden'),
            successVisible: !root.querySelector('.org-form-status--success')?.hasAttribute('hidden'),
            successText: root.querySelector('.org-form-status--success')?.textContent.trim()
        };
    }""")
    print("CAPTURED:", captured)
    print("UI:", ui)
    pg.close()
    b.close()
