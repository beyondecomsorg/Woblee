from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 375, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto(
        "https://wobleedesigns.com/?contact_posted=true&preview_theme_id=190850662551#org-custom-tee-form-template--28539741601943__customised_organisation_banner",
        wait_until="domcontentloaded",
        timeout=30000,
    )
    pg.wait_for_selector('[data-testid="customised-organisation-banner"]', timeout=15000)
    pg.wait_for_timeout(500)

    first_load = pg.evaluate("""() => {
        const m = document.querySelector('[data-testid="customised-organisation-banner"] .org-modal-overlay');
        return {
            isOpen: m?.classList.contains('is-open'),
            title: m?.querySelector('.org-modal-title')?.textContent.trim(),
            hasSubtitle: !!m?.querySelector('.org-modal-subtitle'),
            statusText: m?.querySelector('[data-org-form-state]')?.textContent.trim(),
            urlAfter: window.location.href
        };
    }""")
    print("FIRST LOAD:", first_load)

    pg.reload(wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_timeout(800)
    after_reload = pg.evaluate("""() => {
        const m = document.querySelector('[data-testid="customised-organisation-banner"] .org-modal-overlay');
        return {
            isOpen: m?.classList.contains('is-open'),
            url: window.location.href
        };
    }""")
    print("AFTER RELOAD:", after_reload)

    pg.close()
    b.close()
