from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    for width in [375, 1280]:
        pg = b.new_page(viewport={"width": width, "height": 844})
        pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
        pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_selector('[data-testid="customised-organisation-banner"]', timeout=15000)
        pg.locator('[data-testid="customised-organisation-banner"] .org-banner-trigger').scroll_into_view_if_needed()
        pg.wait_for_timeout(500)

        before = pg.evaluate("""() => {
            const s = document.querySelector('[data-testid="customised-organisation-banner"]');
            const wrap = s?.closest('.shopify-section');
            const prev = wrap?.previousElementSibling;
            const img = s?.querySelector('.org-banner-img');
            return {
                winW: window.innerWidth,
                docScrollW: document.documentElement.scrollWidth,
                wrapRect: wrap?.getBoundingClientRect(),
                prevRect: prev?.getBoundingClientRect(),
                imgRect: img?.getBoundingClientRect(),
                imgSrc: img?.getAttribute('src'),
                imgNaturalW: img?.naturalWidth,
                overflow: document.documentElement.scrollWidth > window.innerWidth
            };
        }""")

        pg.click('[data-testid="customised-organisation-banner"] .org-banner-trigger')
        pg.wait_for_timeout(300)
        modal_open = pg.evaluate("""() => {
            const m = document.querySelector('[data-testid="customised-organisation-banner"] .org-modal-overlay');
            const f = m?.querySelector('form');
            return {
                isOpen: m?.classList.contains('is-open'),
                hasForm: !!f,
                action: f?.getAttribute('action')
            };
        }""")
        print(f"width={width}: before={before}, modal={modal_open}")
        pg.close()
    b.close()
