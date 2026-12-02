from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    for width in [375, 1280]:
        pg = b.new_page(viewport={"width": width, "height": 844})
        pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
        pg.goto("https://wobleedesigns.com/collections/kids?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_selector("results-list", timeout=15000)
        pg.wait_for_timeout(800)
        res = pg.evaluate("""() => {
            function inspect(card) {
                if (!card) return null;
                const titleEl = card.querySelector('a[ref="productTitleLink"] p, a.contents.user-select-text p, .text-block p');
                const priceEl = card.querySelector('product-price .price');
                const compareEl = card.querySelector('.compare-at-price, .price-item--regular');
                const ts = titleEl ? getComputedStyle(titleEl) : null;
                const ps = priceEl ? getComputedStyle(priceEl) : null;
                const cs = compareEl ? getComputedStyle(compareEl) : null;
                return {
                    titleFontSize: ts?.fontSize,
                    titleFontWeight: ts?.fontWeight,
                    priceFontSize: ps?.fontSize,
                    priceFontWeight: ps?.fontWeight,
                    compareFontSize: cs?.fontSize
                };
            }
            return {
                main: inspect(document.querySelector('results-list product-card')),
                ymal: inspect(document.querySelector('[data-testid="collection-you-may-also-like"] product-card'))
            };
        }""")
        print(f"width={width}:", res)
        pg.close()
    b.close()
