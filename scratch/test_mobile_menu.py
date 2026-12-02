from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:
        browser = p.chromium.launch(channel="chrome")
    except Exception:
        browser = p.chromium.launch(channel="msedge")

    for width in [320, 375, 390, 430]:
        page = browser.new_page(viewport={"width": width, "height": 844})
        page.add_init_script("localStorage.setItem('woblee_first_order_submitted', '1');")
        page.goto("https://wobleedesigns.com/?preview_theme_id=189940301975", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector("header-drawer", timeout=15000)
        page.wait_for_timeout(500)

        header_info = page.evaluate("""() => {
            const badge = document.querySelector('.header-drawer-new-badge');
            const ham = document.querySelector('.header-drawer-icon--open');
            const search = document.querySelector('.header-actions__search-icon, .search-action, [aria-label*="Search"]');
            const logo = document.querySelector('.header-logo, .header__heading-link');
            const bRect = badge ? badge.getBoundingClientRect() : null;
            const hRect = ham ? ham.getBoundingClientRect() : null;
            const lRect = logo ? logo.getBoundingClientRect() : null;
            const sRect = search ? search.getBoundingClientRect() : null;
            const bStyle = badge ? getComputedStyle(badge) : null;
            return {
                badgeVisible: badge ? bStyle.display !== 'none' : false,
                badgeAnim: bStyle ? bStyle.animationName : null,
                badgeRect: bRect ? { left: Math.round(bRect.left), right: Math.round(bRect.right), top: Math.round(bRect.top), bottom: Math.round(bRect.bottom) } : null,
                hamRect: hRect ? { left: Math.round(hRect.left), right: Math.round(hRect.right) } : null,
                logoLeft: lRect ? Math.round(lRect.left) : null,
                searchLeft: sRect ? Math.round(sRect.left) : null,
                overlapsLogo: (bRect && lRect) ? bRect.right > lRect.left : false
            };
        }""")

        # Click hamburger to open drawer
        page.click(".header__icon--menu")
        page.wait_for_timeout(400)

        menu_info = page.evaluate("""() => {
            const detailsOpen = document.getElementById('Details-menu-drawer-container')?.hasAttribute('open');
            const bs = document.querySelector('#HeaderDrawer-bestsellers .menu-drawer__menu-item-text, .menu-drawer__menu-item--bestsellers .menu-drawer__menu-item-text');
            const shopAll = document.querySelector('#HeaderDrawer-shop-all .menu-drawer__menu-item-text, .menu-drawer__menu-item--mainlist:not(.menu-drawer__menu-item--bestsellers) .menu-drawer__menu-item-text');
            const trending = document.querySelector('.menu-drawer__menu--childlist .menu-drawer__menu-item-text');
            return {
                drawerOpened: detailsOpen,
                bestsellersColor: bs ? getComputedStyle(bs).color : null,
                otherItemColor: shopAll ? getComputedStyle(shopAll).color : null,
                trendingColor: trending ? getComputedStyle(trending).color : null
            };
        }""")

        # Test close button
        page.click(".menu-drawer__close-button")
        page.wait_for_timeout(300)
        closed_ok = page.evaluate("!document.getElementById('Details-menu-drawer-container')?.hasAttribute('open')")

        print(f"=== Mobile {width}px ===")
        print("  Header:", header_info)
        print("  Menu:", menu_info, "| closedOk:", closed_ok)
        page.close()

    # Desktop check
    dpage = browser.new_page(viewport={"width": 1280, "height": 800})
    dpage.goto("https://wobleedesigns.com/?preview_theme_id=189940301975", wait_until="domcontentloaded", timeout=30000)
    dpage.wait_for_timeout(800)
    desktop_badge = dpage.evaluate("""() => {
        const badge = document.querySelector('.header-drawer-new-badge');
        if (!badge) return 'not-in-dom';
        const s = getComputedStyle(badge);
        return { display: s.display, width: badge.getBoundingClientRect().width };
    }""")
    print("=== Desktop 1280px ===")
    print("  Badge:", desktop_badge)
    dpage.close()
    browser.close()
