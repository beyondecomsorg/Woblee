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

    # Click active slide image on mobile
    pg.locator("media-gallery slideshow-slide:visible").first.click()
    pg.wait_for_timeout(800)

    res = pg.evaluate("""() => {
        const dlg = document.querySelector('zoom-dialog dialog');
        const tCont = dlg?.querySelector('.dialog-thumbnails-list-container');
        const tList = dlg?.querySelector('.dialog-thumbnails-list');
        const gal = dlg?.querySelector('.dialog-zoomed-gallery');
        const firstLi = gal?.querySelector('li:not([hidden])');
        const img = firstLi?.querySelector('img');
        return {
            open: dlg?.open,
            dlgRect: dlg?.getBoundingClientRect(),
            tContStyle: tCont ? { pos: getComputedStyle(tCont).position, bottom: getComputedStyle(tCont).bottom, rect: tCont.getBoundingClientRect() } : null,
            tListStyle: tList ? { pos: getComputedStyle(tList).position, dir: getComputedStyle(tList).flexDirection, rect: tList.getBoundingClientRect() } : null,
            galStyle: gal ? { display: getComputedStyle(gal).display, overflowX: getComputedStyle(gal).overflowX, rect: gal.getBoundingClientRect() } : null,
            firstLiRect: firstLi?.getBoundingClientRect(),
            imgRect: img?.getBoundingClientRect()
        };
    }""")
    print(res)
    pg.close()
    b.close()
