from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/collections/artistic?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector("results-list", timeout=15000)
    pg.wait_for_timeout(800)
    cards = pg.evaluate("""() => Array.from(document.querySelectorAll('results-list product-card')).slice(0, 4).map(c => ({
        title: c.querySelector('a[ref="productTitleLink"]')?.textContent.trim(),
        price: c.querySelector('product-price .price, .price-item--sale')?.textContent.trim(),
        compare: c.querySelector('.compare-at-price, .price-item--regular')?.textContent.trim() || null,
        discount: c.querySelector('.price-item__discount')?.textContent.trim() || null
    }))""")
    print("ARTISTIC:", cards)

    cart_res = pg.evaluate("""async () => {
        const pr = await fetch('/products.json?limit=1').then(r => r.json());
        const vid = pr.products[0].variants[0].id;
        await fetch('/cart/add.js', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id: vid, quantity: 1})});
        const cart = await fetch('/cart.js').then(r => r.json());
        return {
            item_count: cart.item_count,
            total_discount: cart.total_discount,
            cart_level_discount_applications: cart.cart_level_discount_applications
        };
    }""")
    print("CART.JS:", cart_res)
    pg.close()
    b.close()
