import urllib.request, json
from playwright.sync_api import sync_playwright

data = json.loads(urllib.request.urlopen(urllib.request.Request("https://wobleedesigns.com/products.json?limit=25", headers={"User-Agent": "Mozilla/5.0"})).read().decode("utf-8"))
products = data["products"]
prod_small = next((p for p in products if len(p["images"]) <= 5), products[0])
prod_large = next((p for p in products if len(p["images"]) >= 8), products[0])

print("Test Product A (<=5):", prod_small["handle"], "images:", len(prod_small["images"]))
print("Test Product B (8+):", prod_large["handle"], "images:", len(prod_large["images"]))

with sync_playwright() as p:
    try:
        browser = p.chromium.launch(channel="chrome")
    except Exception:
        browser = p.chromium.launch(channel="msedge")

    for label, prod in [("Product A", prod_small), ("Product B", prod_large)]:
        for width in [375, 1280]:
            page = browser.new_page(viewport={"width": width, "height": 844})
            page.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
            page.goto(f"https://wobleedesigns.com/products/{prod['handle']}?preview_theme_id=189940301975", wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector("media-gallery", timeout=15000)
            page.wait_for_timeout(800)

            res = page.evaluate("""() => {
                const mg = document.querySelector('media-gallery');
                const slides = Array.from(mg.querySelectorAll('slideshow-slide'));
                const visibleSlides = slides.filter(s => !s.hasAttribute('hidden') && getComputedStyle(s).display !== 'none');
                const gridItems = Array.from(mg.querySelectorAll('ul.media-gallery__grid > li[data-media-id]'));
                const visibleGrid = gridItems.filter(li => !li.hasAttribute('hidden') && getComputedStyle(li).display !== 'none');
                const ext = document.querySelector('.product-extended-gallery-wrapper, .product-extended-gallery');
                return {
                    totalSlides: slides.length,
                    visibleSlides: visibleSlides.length,
                    totalGrid: gridItems.length,
                    visibleGrid: visibleGrid.length,
                    hasExtendedGallery: !!ext,
                    overflow: document.documentElement.scrollWidth > window.innerWidth
                };
            }""")
            print(f"  {label} @ {width}px:", res)
            page.close()
    browser.close()
