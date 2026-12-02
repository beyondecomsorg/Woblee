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
        pg.evaluate("document.querySelector('#insta-feed')?.scrollIntoView()")
        try:
            pg.wait_for_selector("#insta-feed h2", timeout=8000)
        except Exception:
            pg.wait_for_timeout(1500)
        res = pg.evaluate("""() => {
            const headings = Array.from(document.querySelectorAll('main h2')).slice(0, 12).map(h => {
                const s = getComputedStyle(h);
                return {
                    text: h.innerText.trim().slice(0, 40),
                    id: h.closest('[id]')?.id || '',
                    fontFamily: s.fontFamily,
                    fontSize: s.fontSize,
                    fontWeight: s.fontWeight,
                    color: s.color,
                    textTransform: s.textTransform,
                    letterSpacing: s.letterSpacing,
                    textAlign: s.textAlign
                };
            });
            const insta = document.querySelector('#insta-feed h2');
            const is = insta ? getComputedStyle(insta) : null;
            return {
                headings,
                insta: insta ? {
                    fontFamily: is.fontFamily,
                    fontSize: is.fontSize,
                    fontWeight: is.fontWeight,
                    color: is.color,
                    textTransform: is.textTransform,
                    textAlign: is.textAlign
                } : null
            };
        }""")
        print(f"=== width={w} ===")
        for h in res["headings"]:
            print(" ", h)
        print("  INSTA:", res["insta"])
        pg.close()
    b.close()
