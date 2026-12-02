from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/products/nocturnal-life-mens-tee?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector(".media-gallery__grid", timeout=15000)
    pg.wait_for_timeout(800)
    res = pg.evaluate("""() => {
        const grid = document.querySelector('.media-gallery__grid');
        const gridRect = grid.getBoundingClientRect();
        const items = Array.from(grid.querySelectorAll('.product-media-container')).filter(el => getComputedStyle(el).display !== 'none');
        const rects = items.slice(0, 5).map((el, i) => {
            const r = el.getBoundingClientRect();
            return {
                idx: i,
                left: Math.round(r.left - gridRect.left),
                right: Math.round(r.right - gridRect.left),
                width: Math.round(r.width)
            };
        });
        return {
            gridWidth: Math.round(gridRect.width),
            scrollLeft: grid.scrollLeft,
            visibleCount: items.length,
            first5: rects
        };
    }""")
    print(res)
    pg.close()
    b.close()
