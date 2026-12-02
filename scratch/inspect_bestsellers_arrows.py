from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector('[id*="product_list_aak7xm"]', timeout=15000)
    pg.wait_for_timeout(500)
    res = pg.evaluate("""() => {
        const sec = document.querySelector('[id*="product_list_aak7xm"]');
        const arrows = sec?.querySelector('slideshow-arrows');
        const btns = Array.from(sec?.querySelectorAll('slideshow-arrows .slideshow-control') || []);
        return {
            arrowsRect: arrows?.getBoundingClientRect(),
            arrowsStyle: arrows ? {
                display: getComputedStyle(arrows).display,
                opacity: getComputedStyle(arrows).opacity,
                visibility: getComputedStyle(arrows).visibility,
                position: getComputedStyle(arrows).position,
                zIndex: getComputedStyle(arrows).zIndex
            } : null,
            btns: btns.map(b => ({
                cls: b.className,
                rect: b.getBoundingClientRect(),
                display: getComputedStyle(b).display,
                opacity: getComputedStyle(b).opacity,
                visibility: getComputedStyle(b).visibility,
                disabled: b.disabled,
                hiddenAttr: b.hasAttribute('hidden')
            }))
        };
    }""")
    print(res)
    pg.close()
    b.close()
