from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    for w in [1280, 375]:
        pg = b.new_page(viewport={"width": w, "height": 844})
        pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
        pg.goto("https://wobleedesigns.com/", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_selector(".splide__slide", timeout=15000)
        pg.wait_for_timeout(1000)
        res = pg.evaluate("""() => {
            const slides = Array.from(document.querySelectorAll('[id*="custom_hero_section"] .splide__slide:not(.splide__slide--clone)'));
            return slides.map((s, i) => {
                const vids = Array.from(s.querySelectorAll('video')).map(v => ({
                    cls: v.className,
                    src: v.currentSrc || v.querySelector('source')?.src || v.getAttribute('src'),
                    autoplay: v.autoplay,
                    loop: v.loop,
                    muted: v.muted,
                    playsInline: v.playsInline,
                    paused: v.paused,
                    readyState: v.readyState,
                    display: getComputedStyle(v).display,
                    rect: v.getBoundingClientRect()
                }));
                return { idx: i, rect: s.getBoundingClientRect(), vids };
            });
        }""")
        print(f"width={w}:", res)
        pg.close()
    b.close()
