import urllib.request, json
from playwright.sync_api import sync_playwright

data = json.loads(urllib.request.urlopen(urllib.request.Request("https://wobleedesigns.com/products.json?limit=50", headers={"User-Agent": "Mozilla/5.0"})).read().decode("utf-8"))
multi_color = []
for prod in data["products"]:
    for opt in prod.get("options", []):
        if "color" in opt["name"].lower() and len(opt["values"]) >= 2:
            multi_color.append((prod["handle"], opt["values"]))
            break
    if len(multi_color) >= 3:
        break

print("Testing 3 multi-color products:", [(h, v) for h, v in multi_color])

with sync_playwright() as p:
    try:
        browser = p.chromium.launch(channel="chrome")
    except Exception:
        browser = p.chromium.launch(channel="msedge")

    for handle, colors in multi_color:
        page = browser.new_page(viewport={"width": 375, "height": 844})
        page.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
        page.goto(f"https://wobleedesigns.com/products/{handle}?preview_theme_id=189940301975", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector("media-gallery", timeout=15000)
        page.wait_for_timeout(1000)

        def get_counts():
            return page.evaluate("""() => {
                const mg = document.querySelector('media-gallery');
                const visibleSlides = Array.from(mg.querySelectorAll('slideshow-slide')).filter(s => !s.hasAttribute('hidden') && getComputedStyle(s).display !== 'none');
                const visibleDots = Array.from(mg.querySelectorAll('.slideshow-controls__dots > li')).filter(li => !li.hasAttribute('hidden') && getComputedStyle(li).display !== 'none');
                const visibleGrid = Array.from(mg.querySelectorAll('ul.media-gallery__grid > li[data-media-id]')).filter(li => !li.hasAttribute('hidden') && getComputedStyle(li).display !== 'none');
                return {
                    visibleSlides: visibleSlides.length,
                    visibleDots: visibleDots.length,
                    visibleGrid: visibleGrid.length
                };
            }""")

        c1 = get_counts()
        # Click second color swatch/input
        swatches = page.locator("variant-picker input[type='radio'][name*='Color'], variant-picker input[type='radio'][name*='color']")
        count_sw = swatches.count()
        c2 = None
        c1_back = None
        if count_sw >= 2:
            # Find the non-checked color label
            page.evaluate("""() => {
                const inputs = Array.from(document.querySelectorAll("variant-picker input[type='radio']"));
                const colorInputs = inputs.filter(i => (i.name || '').toLowerCase().includes('color'));
                const unchecked = colorInputs.find(i => !i.checked);
                if (unchecked) {
                    const lbl = unchecked.closest('label') || document.querySelector(`label[for="${unchecked.id}"]`);
                    if (lbl) lbl.click();
                    else unchecked.click();
                }
            }""")
            page.wait_for_timeout(1000)
            c2 = get_counts()

            # Switch back to first color
            page.evaluate("""() => {
                const inputs = Array.from(document.querySelectorAll("variant-picker input[type='radio']"));
                const colorInputs = inputs.filter(i => (i.name || '').toLowerCase().includes('color'));
                const unchecked = colorInputs.find(i => !i.checked);
                if (unchecked) {
                    const lbl = unchecked.closest('label') || document.querySelector(`label[for="${unchecked.id}"]`);
                    if (lbl) lbl.click();
                    else unchecked.click();
                }
            }""")
            page.wait_for_timeout(1000)
            c1_back = get_counts()

        print(f"=== {handle} (colors={colors}) ===")
        print("  Color A:", c1)
        print("  Color B:", c2)
        print("  Back to A:", c1_back)
        page.close()
    browser.close()
