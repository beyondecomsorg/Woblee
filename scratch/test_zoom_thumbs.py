from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    errors = []
    pg.on("pageerror", lambda err: errors.append(str(err)))
    pg.goto("https://wobleedesigns.com/products/nocturnal-life-mens-tee?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector("media-gallery", timeout=15000)
    pg.wait_for_timeout(1000)

    # Click first product image zoom button or image
    pg.locator(".media-gallery__grid .product-media-container").first.click()
    pg.wait_for_timeout(800)

    info = pg.evaluate("""() => {
        const dlg = document.querySelector('zoom-dialog dialog');
        const thumbs = Array.from(document.querySelectorAll('.dialog-thumbnails-list__thumbnail')).filter(el => getComputedStyle(el).display !== 'none');
        const t3 = thumbs[2];
        const rect = t3 ? t3.getBoundingClientRect() : null;
        const hitEl = rect ? document.elementFromPoint(rect.left + rect.width/2, rect.top + rect.height/2) : null;
        return {
            open: dlg ? dlg.open : false,
            thumbCount: thumbs.length,
            t3OnClick: t3 ? t3.getAttribute('on:click') : null,
            t3PointerEvents: t3 ? getComputedStyle(t3).pointerEvents : null,
            hitTag: hitEl ? hitEl.tagName + '.' + hitEl.className : null,
            hitInsideThumb: t3 && hitEl ? t3.contains(hitEl) : false
        };
    }""")
    print("BEFORE CLICK:", info)

    # Try clicking 3rd visible thumbnail
    visible_thumbs = pg.locator(".dialog-thumbnails-list__thumbnail:visible")
    if visible_thumbs.count() >= 3:
        visible_thumbs.nth(2).click()
        pg.wait_for_timeout(800)

    after = pg.evaluate("""() => {
        const dlg = document.querySelector('zoom-dialog dialog');
        const thumbs = Array.from(document.querySelectorAll('.dialog-thumbnails-list__thumbnail')).filter(el => getComputedStyle(el).display !== 'none');
        const selectedIdx = thumbs.findIndex(el => el.getAttribute('aria-selected') === 'true');
        return {
            open: dlg ? dlg.open : false,
            scrollTop: dlg ? dlg.scrollTop : null,
            selectedIdx,
            errors: window.__errors
        };
    }""")
    print("AFTER CLICK:", after, "PAGE ERRORS:", errors)
    pg.close()
    b.close()
