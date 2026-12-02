import urllib.request, json
from playwright.sync_api import sync_playwright

data = json.loads(urllib.request.urlopen(urllib.request.Request("https://wobleedesigns.com/products.json?limit=1", headers={"User-Agent": "Mozilla/5.0"})).read().decode("utf-8"))
handle = data["products"][0]["handle"]

with sync_playwright() as p:
    try:
        browser = p.chromium.launch(channel="chrome")
    except Exception:
        browser = p.chromium.launch(channel="msedge")

    page = browser.new_page(viewport={"width": 375, "height": 844})
    page.goto(f"https://wobleedesigns.myshopify.com/products/{handle}?preview_theme_id=189940301975", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_selector("sticky-add-to-cart", state="attached", timeout=15000)
    page.wait_for_timeout(500)

    stuck_top = page.evaluate("document.querySelector('.sticky-add-to-cart__bar')?.getAttribute('data-stuck')")
    page.evaluate("document.querySelector('.buy-buttons-block')?.scrollIntoView({ block: 'center' })")
    page.wait_for_timeout(500)
    stuck_on_btn = page.evaluate("document.querySelector('.sticky-add-to-cart__bar')?.getAttribute('data-stuck')")
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(500)
    stuck_bottom = page.evaluate("document.querySelector('.sticky-add-to-cart__bar')?.getAttribute('data-stuck')")

    print("stuck_at_top:", stuck_top)
    print("stuck_when_main_btn_visible:", stuck_on_btn)
    print("stuck_at_bottom:", stuck_bottom)
    browser.close()
