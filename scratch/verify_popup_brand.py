from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch(channel="msedge")

    ctx = b.new_context(viewport={"width": 1280, "height": 844})
    pg = ctx.new_page()
    pg.goto("https://wobleedesigns.com/?preview_theme_id=190850662551", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_selector("#woblee-first-order-popup.is-open", timeout=10000)

    styles = pg.evaluate("""() => {
        const title = document.querySelector('#wfo-heading');
        const btn = document.querySelector('#wfo-submit-btn');
        return {
            titleColor: getComputedStyle(title).color,
            btnBg: getComputedStyle(btn).backgroundColor,
            btnColor: getComputedStyle(btn).color,
            shownFlag: localStorage.getItem('woblee_first_order_shown')
        };
    }""")
    print("POPUP OPEN:", styles)

    # Close popup and reload to verify "show only once"
    pg.click("#wfo-close-btn")
    pg.wait_for_timeout(300)
    pg.reload(wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_timeout(3600)
    reopened = pg.evaluate("document.querySelector('#woblee-first-order-popup')?.classList.contains('is-open')")
    print("REOPENED AFTER CLOSE + RELOAD:", reopened)

    # Verify success state + copy code styles
    pg.evaluate("""() => {
        document.getElementById('woblee-first-order-popup').classList.add('is-open');
        document.getElementById('wfo-form-state').hidden = true;
        document.getElementById('wfo-success-state').hidden = false;
    }""")
    pg.click("#wfo-copy-btn")
    pg.wait_for_timeout(200)
    success_info = pg.evaluate("""() => {
        const h = document.querySelector('.wfo-success-title');
        const copy = document.querySelector('#wfo-copy-btn');
        const icon = document.querySelector('.wfo-success-icon');
        const box = document.querySelector('.wfo-coupon-box');
        return {
            headingText: h.textContent.trim(),
            headingColor: getComputedStyle(h).color,
            copyText: copy.textContent.trim(),
            copyBg: getComputedStyle(copy).backgroundColor,
            copyColor: getComputedStyle(copy).color,
            iconBg: getComputedStyle(icon).backgroundColor,
            boxBg: getComputedStyle(box).backgroundColor
        };
    }""")
    print("SUCCESS STATE:", success_info)

    ctx.close()
    b.close()
