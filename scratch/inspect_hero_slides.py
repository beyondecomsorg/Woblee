from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector(".hs-slide-block--slide_m6Aqhh", timeout=15000)
    pg.locator('[id*="custom_hero_section"] .splide__pagination__page').nth(1).click()
    pg.wait_for_timeout(1500)
    res = pg.evaluate("""() => {
        const s = document.querySelector('.hs-slide-block--slide_m6Aqhh.is-active') || document.querySelector('.hs-slide-block--slide_m6Aqhh');
        const v = s.querySelector('.hs-slide__video--desktop');
        return {
            isActive: s.classList.contains('is-active'),
            paused: v?.paused,
            currentTime: v?.currentTime,
            duration: v?.duration,
            ended: v?.ended,
            loop: v?.loop,
            videoWidth: v?.videoWidth,
            videoHeight: v?.videoHeight,
            rect: v?.getBoundingClientRect()
        };
    }""")
    print("SLIDE m6Aqhh:", res)
    pg.close()
    b.close()
