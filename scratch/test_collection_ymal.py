from playwright.sync_api import sync_playwright

collections_to_test = ["kids", "men", "women", "bestsellers"]

with sync_playwright() as p:
    try:
        browser = p.chromium.launch(channel="chrome")
    except Exception:
        browser = p.chromium.launch(channel="msedge")

    for col in collections_to_test:
        for width in [375, 1280]:
            page = browser.new_page(viewport={"width": width, "height": 844})
            page.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
            page.goto(f"https://wobleedesigns.com/collections/{col}?preview_theme_id=189940301975", wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector("results-list", timeout=15000)
            page.wait_for_timeout(800)

            res = page.evaluate("""() => {
                const mainIds = Array.from(document.querySelectorAll('results-list product-card')).map(el => el.getAttribute('data-product-id'));
                const ymal = document.querySelector('[data-testid="collection-you-may-also-like"]');
                const ymalCards = ymal ? Array.from(ymal.querySelectorAll('product-card')) : [];
                const ymalIds = ymalCards.map(el => el.getAttribute('data-product-id'));
                const duplicates = ymalIds.filter(id => mainIds.includes(id));
                const heading = ymal ? ymal.querySelector('.collection-ymal__heading')?.innerText.trim() : null;
                const firstYmalCard = ymalCards[0];
                const hasPrice = firstYmalCard ? !!firstYmalCard.querySelector('product-price') : false;
                const hasWishlist = firstYmalCard ? !!firstYmalCard.querySelector('.hulk-wishlist-card-btn-wrapper') : false;
                return {
                    mainCount: mainIds.length,
                    hasYmal: !!ymal,
                    heading,
                    ymalCount: ymalIds.length,
                    duplicatesCount: duplicates.length,
                    hasPrice,
                    hasWishlist,
                    overflow: document.documentElement.scrollWidth > window.innerWidth
                };
            }""")
            print(f"=== /collections/{col} @ {width}px === {res}")
            page.close()

    # Verify not on homepage
    hpage = browser.new_page(viewport={"width": 375, "height": 844})
    hpage.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    hpage.goto("https://wobleedesigns.com/?preview_theme_id=189940301975", wait_until="domcontentloaded", timeout=30000)
    hpage.wait_for_timeout(800)
    home_has_ymal = hpage.evaluate("!!document.querySelector('[data-testid=\"collection-you-may-also-like\"]')")
    print("=== Homepage has collection YMAL? ===", home_has_ymal)
    hpage.close()
    browser.close()
