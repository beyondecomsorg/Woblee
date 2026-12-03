import json
import urllib.request
from playwright.sync_api import sync_playwright

# 1. Fetch store products API to get ground-truth selling & compare-at prices
products_data = json.loads(
    urllib.request.urlopen("https://wobleedesigns.com/products.json?limit=20").read()
)["products"]
truth = {}
for prod in products_data:
    v = prod["variants"][0]
    truth[prod["handle"]] = {
        "title": prod["title"],
        "price": float(v["price"]),
        "compare_at_price": float(v["compare_at_price"]) if v["compare_at_price"] else None,
    }

SAMPLE_HANDLE = products_data[0]["handle"]
OLD_CODES = ["WOBLEE10", "EXTRA15", "EXTRA20", "BUY2", "BUY3", "WELCOME10", "DIWALI10", "FIRST200", "15% OFF", "20% OFF"]

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    for width in [1280, 375]:
        print(f"\n================ VIEWPORT {width}px ================")
        pg = b.new_page(viewport={"width": width, "height": 844})

        # A. Homepage
        pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(5500)  # wait past 5s popup timer
        home_info = pg.evaluate("""(oldCodes) => {
            const bodyText = document.body.innerText || '';
            const foundCodes = oldCodes.filter(c => bodyText.toUpperCase().includes(c.toUpperCase()));
            const popupOpen = !!document.querySelector('#woblee-first-order-popup.is-open');
            const popupTitle = document.querySelector('#wfo-heading')?.textContent.trim() || null;
            const cards = Array.from(document.querySelectorAll('product-card')).slice(0, 6).map(c => ({
                title: c.querySelector('a[ref="productTitleLink"], .product-title')?.textContent.trim(),
                price: c.querySelector('product-price .price, .price-item--sale')?.textContent.trim(),
                compare: c.querySelector('.compare-at-price, .price-item--regular')?.textContent.trim() || null,
                badge: c.querySelector('.badge, [class*="badge"], .discount')?.textContent.trim() || null
            }));
            return { foundCodes, popupOpen, popupTitle, cardsCount: document.querySelectorAll('product-card').length, sampleCards: cards, hasEOSS: bodyText.toUpperCase().includes('EOSS') };
        }""", OLD_CODES)
        print("HOME:", home_info)

        # B. Collection page
        pg.goto("https://wobleedesigns.com/collections/bestsellers?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_selector("results-list", timeout=15000)
        pg.wait_for_timeout(800)
        col_info = pg.evaluate("""(oldCodes) => {
            const bodyText = document.body.innerText || '';
            const foundCodes = oldCodes.filter(c => bodyText.toUpperCase().includes(c.toUpperCase()));
            const cards = Array.from(document.querySelectorAll('results-list product-card')).slice(0, 6).map(c => ({
                title: c.querySelector('a[ref="productTitleLink"], .product-title')?.textContent.trim(),
                price: c.querySelector('product-price .price, .price-item--sale')?.textContent.trim(),
                compare: c.querySelector('.compare-at-price, .price-item--regular')?.textContent.trim() || null,
                discount: c.querySelector('.price-item__discount')?.textContent.trim() || null
            }));
            return { foundCodes, cards, hasEOSS: bodyText.toUpperCase().includes('EOSS') };
        }""", OLD_CODES)
        print("COLLECTION (bestsellers):", col_info)

        # C. PDP + Add to Cart + Cart Drawer
        pg.goto(f"https://wobleedesigns.com/products/{SAMPLE_HANDLE}?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_selector("product-price", timeout=15000)
        pg.wait_for_timeout(800)
        pdp_info = pg.evaluate("""(oldCodes) => {
            const bodyText = document.body.innerText || '';
            const foundCodes = oldCodes.filter(c => bodyText.toUpperCase().includes(c.toUpperCase()));
            const price = document.querySelector('.product-information product-price .price, .product-information .price-item--sale')?.textContent.trim();
            const compare = document.querySelector('.product-information .compare-at-price, .product-information .price-item--regular')?.textContent.trim() || null;
            const offersCount = document.querySelectorAll('.ab-container').length;
            return { foundCodes, price, compare, offersCount, hasEOSS: bodyText.toUpperCase().includes('EOSS') };
        }""", OLD_CODES)
        print(f"PDP ({SAMPLE_HANDLE}) truth={truth[SAMPLE_HANDLE]}:", pdp_info)

        # D. Cart page
        pg.goto("https://wobleedesigns.com/cart?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(1000)
        cart_info = pg.evaluate("""(oldCodes) => {
            const bodyText = document.body.innerText || '';
            const foundCodes = oldCodes.filter(c => bodyText.toUpperCase().includes(c.toUpperCase()));
            const progressBarCount = document.querySelectorAll('cart-progress-bar').length;
            return { foundCodes, progressBarCount, hasEOSS: bodyText.toUpperCase().includes('EOSS') };
        }""", OLD_CODES)
        print("CART PAGE:", cart_info)

        pg.close()
    b.close()
