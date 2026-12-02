from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    pg = b.new_page(viewport={"width": 1280, "height": 844})
    pg.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector("footer.custom-footer", timeout=15000)
    pg.wait_for_timeout(500)

    res = pg.evaluate("""() => {
        const footerUsp = document.querySelectorAll('.custom-footer__usp').length;
        const promoBars = Array.from(document.querySelectorAll('.section-promotion-marquee')).map(s => ({
            id: s.id,
            top: Math.round(s.getBoundingClientRect().top),
            text: s.innerText.replace(/\\s+/g, ' ').slice(0, 80)
        }));
        const marketplace = document.querySelector('[id*="marketplace_availability"]');
        const instafeed = document.querySelector('[id*="1788170817aeb34265"]');
        return {
            footerUspCount: footerUsp,
            promoBars,
            marketplaceTop: marketplace ? Math.round(marketplace.getBoundingClientRect().top) : null,
            instafeedTop: instafeed ? Math.round(instafeed.getBoundingClientRect().top) : null
        };
    }""")
    print(res)
    pg.close()
    b.close()
