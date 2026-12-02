from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")
    for tid, cols in [("189940301975", ["men-artistic-tee", "boxy1", "all", "kids"]), ("190850662551", ["kids"])]:
        for col in cols:
            pg = b.new_page()
            pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
            pg.goto(f"https://wobleedesigns.com/collections/{col}?preview_theme_id={tid}", wait_until="domcontentloaded", timeout=30000)
            pg.wait_for_timeout(1200)
            res = pg.evaluate("""() => {
                const ymal = document.querySelector('[data-testid="collection-you-may-also-like"]');
                return {
                    hasYmal: !!ymal,
                    cards: ymal ? ymal.querySelectorAll('product-card').length : 0,
                    mainCards: document.querySelectorAll('results-list product-card').length,
                    display: ymal ? getComputedStyle(ymal).display : null,
                    height: ymal ? ymal.getBoundingClientRect().height : 0
                };
            }""")
            print(tid, col, res)
            pg.close()
    b.close()
