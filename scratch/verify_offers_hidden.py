from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/products/nocturnal-life-mens-tee?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector(".pdp-urgency-feature-group", timeout=15000)
    res = pg.evaluate("""() => ({
        urgencyRowCount: document.querySelectorAll('.pdp-urgency-row').length,
        offersCarouselCount: document.querySelectorAll('.ab-container').length
    })""")
    print(res)
    pg.close()
    b.close()
