from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    for w in [375, 1280]:
        pg = b.new_page(viewport={"width": w, "height": 844})
        pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
        pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_selector('[id*="product_list_aak7xm"]', timeout=15000)
        pg.wait_for_timeout(400)
        res = pg.evaluate("""() => {
            const sec = document.querySelector('[id*="product_list_aak7xm"]');
            const arrows = sec?.querySelector('slideshow-arrows');
            const btn = sec?.querySelector('.product-list__bottom-btn');
            return {
                arrowsVisible: arrows ? getComputedStyle(arrows).display !== 'none' : false,
                btnText: btn ? btn.textContent.trim() : null,
                btnHref: btn ? btn.getAttribute('href') : null,
                overflow: document.documentElement.scrollWidth > window.innerWidth
            };
        }""")
        print(f"width={w}:", res)
        pg.close()
    b.close()
