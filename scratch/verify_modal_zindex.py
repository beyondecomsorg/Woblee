from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector('[data-testid="customised-organisation-banner"]', timeout=15000)

    pg.locator('[data-testid="customised-organisation-banner"] .org-banner-trigger').scroll_into_view_if_needed()
    pg.wait_for_timeout(300)
    pg.click('[data-testid="customised-organisation-banner"] .org-banner-trigger')
    pg.wait_for_timeout(300)

    hit = pg.evaluate("""() => {
        const modal = document.querySelector('[data-testid="customised-organisation-banner"] .org-modal');
        const mr = modal.getBoundingClientRect();
        const points = [0.25, 0.5, 0.75].map(f => {
            const x = mr.left + mr.width / 2;
            const y = mr.top + mr.height * f;
            const el = document.elementFromPoint(x, y);
            return {
                y: Math.round(y),
                insideModal: modal.contains(el),
                tag: el ? el.tagName + '.' + el.className : null
            };
        });
        return points;
    }""")
    print("MODAL HIT CHECK:", hit)
    pg.close()
    b.close()
