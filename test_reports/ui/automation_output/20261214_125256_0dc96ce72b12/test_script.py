async def run_test(page, output_dir, page_url):
    try:
        await page.set_viewport_size({'width':1440,'height':1000})
        await page.goto('https://cinematic-memories-26--6sske320.preview.emergentagent.com', wait_until='domcontentloaded')
        await page.wait_for_selector('[data-testid="skip-intro-button"]', timeout=10000)
        await page.locator('[data-testid="skip-intro-button"]').evaluate('el=>el.click()')
        await page.wait_for_timeout(1100)
        await page.locator('[data-testid^="memory-card-"]').first.evaluate('el=>el.click()')
        await page.wait_for_timeout(150)
        await page.locator('[data-testid="close-lightbox-button"]').evaluate('el=>el.click()')
        await page.wait_for_timeout(700)
        count = await page.locator('[data-testid="memory-lightbox"]').count()
        if count == 0:
            print('PASS: lightbox unmounts after close animation')
        else:
            print(f'FINDING: lightbox remains mounted after 700ms (count={count})')
            raise AssertionError('lightbox did not unmount')
    except Exception as exc:
        print(f'SCRIPT ERROR: {exc}')
        raise
