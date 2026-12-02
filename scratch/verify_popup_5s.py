from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_timeout(3500)
    at_3_5s = pg.evaluate("document.querySelector('#woblee-first-order-popup')?.classList.contains('is-open')")
    pg.wait_for_timeout(2200)
    at_5_7s = pg.evaluate("document.querySelector('#woblee-first-order-popup')?.classList.contains('is-open')")
    print({"at_3_5s": at_3_5s, "at_5_7s": at_5_7s})
    pg.close()
    b.close()
