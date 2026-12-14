async def run_test(page, output_dir, page_url):
    import json

    results = []

    def ok(name):
        results.append((name, True))
        print(f"PASS: {name}")

    def finding(name, detail):
        results.append((name, False))
        print(f"FINDING: {name} — {detail}")

    try:
        await page.set_viewport_size({"width": 1440, "height": 1000})
        await page.goto("https://cinematic-memories-26--6sske320.preview.emergentagent.com", wait_until="networkidle")
        await page.wait_for_selector('[data-testid="intro-section"]', timeout=10000)
        ok("intro visible")

        for selector, name in [("[data-testid='unlock-memories-button']", "unlock control"), ("[data-testid='skip-intro-button']", "skip control")]:
            if await page.locator(selector).count() == 1:
                ok(name)
            else:
                finding(name, "expected exactly one control")

        await page.locator('[data-testid="unlock-memories-button"]').click()
        await page.wait_for_timeout(1100)
        if await page.locator('[data-testid="intro-section"]').count() == 0 and await page.locator('[data-testid="hero-section"]').is_visible():
            ok("unlock transitions to main site")
        else:
            finding("unlock transition", "intro remained or hero not visible")

        await page.locator('[data-testid="explore-memories-button"]').scroll_into_view_if_needed()
        await page.locator('[data-testid="explore-memories-button"]').click()
        await page.wait_for_timeout(700)
        if await page.locator('[data-testid="gallery-section"]').is_visible():
            ok("explore memories reaches gallery")
        else:
            finding("explore memories", "gallery not visible")

        play = page.locator('[data-testid="music-play-button"]')
        mute = page.locator('[data-testid="music-mute-button"]')
        await play.click(); await page.wait_for_timeout(150)
        await mute.click(); await page.wait_for_timeout(100)
        await mute.click(); await play.click()
        ok("music play/pause and mute controls do not crash with missing asset")

        marquee = page.locator('.marquee-one')
        if await marquee.count() == 1:
            before = await marquee.evaluate("el => getComputedStyle(el).animationPlayState")
            await marquee.hover(); await page.wait_for_timeout(100)
            during = await marquee.evaluate("el => getComputedStyle(el).animationPlayState")
            if before == "running" and during == "paused": ok("gallery marquee pauses on hover")
            else: finding("gallery hover pause", f"state was {before} then {during}")
        else: finding("gallery marquee", "marquee not found")

        cards = page.locator('[data-testid^="memory-card-"]')
        card_count = await cards.count()
        if card_count >= 12: ok(f"continuous gallery renders ({card_count} cards)")
        else: finding("continuous gallery", f"only {card_count} cards rendered")
        first_card = cards.first
        await first_card.scroll_into_view_if_needed(); await first_card.click(); await page.wait_for_timeout(250)
        if await page.locator('[data-testid="memory-lightbox"]').is_visible(): ok("gallery card opens lightbox")
        else: finding("lightbox open", "lightbox not visible")
        caption_before = await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        await page.locator('[data-testid="next-memory-button"]').click(); await page.wait_for_timeout(150)
        caption_next = await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        if caption_next != caption_before: ok("lightbox next changes memory")
        else: finding("lightbox next", "caption did not change")
        await page.locator('[data-testid="previous-memory-button"]').click(); await page.wait_for_timeout(150)
        caption_prev = await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        if caption_prev == caption_before: ok("lightbox previous changes memory")
        else: finding("lightbox previous", "did not return to original memory")
        await page.locator('[data-testid="close-lightbox-button"]').click()
        if await page.locator('[data-testid="memory-lightbox"]').count() == 0: ok("lightbox closes")
        else: finding("lightbox close", "lightbox remained")

        await page.locator('[data-testid="open-letter-button"]').scroll_into_view_if_needed(); await page.locator('[data-testid="open-letter-button"]').click(); await page.wait_for_timeout(250)
        if await page.locator('.envelope.is-open').count() == 1 and await page.locator('[data-testid="open-letter-button"]').count() == 0: ok("letter opens")
        else: finding("letter open", "envelope did not enter open state")

        flip_cards = page.locator('[data-testid^="flip-card-"]')
        await flip_cards.nth(0).scroll_into_view_if_needed(); await flip_cards.nth(0).click(); await page.wait_for_timeout(100)
        await flip_cards.nth(1).click(); await page.wait_for_timeout(100)
        classes = await flip_cards.evaluate_all("els => els.map(e => e.className)")
        if "flipped" in classes[0] and "flipped" in classes[1] if len(classes) > 1 else False:
            finding("independent flip cards", "second click leaves first card flipped; state is exclusive")
        elif len(classes) > 1 and "flipped" not in classes[0] and "flipped" in classes[1]:
            ok("flip card interaction works")
        else:
            finding("flip card interaction", f"unexpected classes {classes[:2]}")

        links = page.locator('[data-testid^="personal-link-"]')
        link_count = await links.count()
        bad_links = []
        for i in range(link_count):
            attrs = await links.nth(i).evaluate("el => ({target: el.target, rel: el.rel, href: el.href})")
            if attrs["target"] != "_blank" or "noreferrer" not in attrs["rel"]:
                bad_links.append(attrs)
        if link_count == 4 and not bad_links: ok("personal links use target blank and noreferrer")
        else: finding("personal links", f"count={link_count}, invalid={bad_links}")

        back = page.locator('[data-testid="back-to-top-button"]')
        await back.scroll_into_view_if_needed(); await back.click(); await page.wait_for_timeout(700)
        y = await page.evaluate("window.scrollY")
        if y < 80: ok("back to top works")
        else: finding("back to top", f"scrollY remained {y}")

        testids = await page.evaluate("""() => { const els = [...document.querySelectorAll('[data-testid]')]; const m = {}; els.forEach(e => { const v=e.getAttribute('data-testid'); m[v]=(m[v]||0)+1; }); return Object.entries(m).filter(([k,v])=>v>1); }""")
        if not testids: ok("data-testid values are unique in rendered desktop DOM")
        else: finding("data-testid uniqueness", json.dumps(testids))

        errors = await page.evaluate("""() => Array.from(document.querySelectorAll('.error, [class*="error"], [id*="error"]')).map(el => el.textContent).join(', ')""")
        if errors: finding("page error messages", errors)
        else: ok("no visible error messages")

    except Exception as exc:
        print(f"SCRIPT ERROR: {exc}")
        raise

    passed = sum(1 for _, value in results if value)
    print(f"RESULT: {passed}/{len(results)} checks passed")
