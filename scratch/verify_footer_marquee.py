from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector("[id*='promotion_marquee']", timeout=15000)
    items = pg.evaluate("""() => Array.from(document.querySelectorAll("[id*='promotion_marquee'] .promotion-marquee__group:first-child .promotion-marquee__item")).map(el => el.textContent.trim())""")
    print("FOOTER MARQUEE ITEMS:", items)
    pg.close()
    b.close()
