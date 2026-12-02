from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 375, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/products/nocturnal-life-mens-tee?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector("media-gallery", timeout=15000)
    pg.wait_for_timeout(800)
    res = pg.evaluate("""() => {
        const dots = document.querySelector('media-gallery .slideshow-controls__dots');
        const controls = document.querySelector('media-gallery .media-gallery__mobile-controls');
        const arrows = document.querySelector('media-gallery slideshow-arrows');
        return {
            dotsDisplay: dots ? getComputedStyle(dots).display : 'missing',
            controlsDisplay: controls ? getComputedStyle(controls).display : 'missing',
            arrowsDisplay: arrows ? getComputedStyle(arrows).display : 'missing'
        };
    }""")
    print(res)
    pg.close()
    b.close()
