async def run_test(page, output_dir, page_url):
    import json
    results=[]
    def ok(n): results.append(True); print('PASS:',n)
    def finding(n,d): results.append(False); print('FINDING:',n,'—',d)
    try:
        await page.set_viewport_size({'width':1440,'height':1000})
        await page.goto('https://cinematic-memories-26--6sske320.preview.emergentagent.com', wait_until='domcontentloaded')
        await page.wait_for_selector('[data-testid="skip-intro-button"]', timeout=10000)
        await page.locator('[data-testid="skip-intro-button"]').click(); await page.wait_for_timeout(1100)
        marquee=page.locator('.marquee-one')
        before=await marquee.evaluate("el=>getComputedStyle(el).animationPlayState")
        await marquee.evaluate("el=>el.dispatchEvent(new MouseEvent('mouseenter',{bubbles:true}))")
        await page.wait_for_timeout(100)
        during=await marquee.evaluate("el=>getComputedStyle(el).animationPlayState")
        if before=='running' and during=='paused': ok('gallery marquee pauses on hover')
        else: finding('gallery hover pause',f'{before}->{during}')

        cards=page.locator('[data-testid^="memory-card-"]'); count=await cards.count()
        if count>=12: ok(f'continuous gallery renders ({count} cards)')
        else: finding('continuous gallery',f'count {count}')
        await cards.first.click(); await page.wait_for_timeout(200)
        if await page.locator('[data-testid="memory-lightbox"]').is_visible(): ok('gallery card opens lightbox')
        else: finding('lightbox open','not visible')
        initial=await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        await page.locator('[data-testid="next-memory-button"]').click(); await page.wait_for_timeout(100)
        nxt=await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        if nxt!=initial: ok('lightbox next changes memory')
        else: finding('lightbox next','caption unchanged')
        await page.locator('[data-testid="previous-memory-button"]').click(); await page.wait_for_timeout(100)
        prv=await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        if prv==initial: ok('lightbox previous changes memory')
        else: finding('lightbox previous',f'expected {initial}, got {prv}')
        await page.locator('[data-testid="close-lightbox-button"]').click()
        if await page.locator('[data-testid="memory-lightbox"]').count()==0: ok('lightbox closes')
        else: finding('lightbox close','still present')

        await page.locator('[data-testid="open-letter-button"]').scroll_into_view_if_needed(); await page.locator('[data-testid="open-letter-button"]').click(); await page.wait_for_timeout(100)
        if await page.locator('.envelope.is-open').count()==1: ok('letter opens')
        else: finding('letter open','not open')

        fc=page.locator('[data-testid^="flip-card-"]'); await fc.nth(0).scroll_into_view_if_needed(); await fc.nth(0).click(); await page.wait_for_timeout(100)
        cls1=await fc.evaluate_all("els=>els.map(e=>e.className)")
        await fc.nth(1).click(); await page.wait_for_timeout(100)
        cls2=await fc.evaluate_all("els=>els.map(e=>e.className)")
        if 'flipped' in cls1[0] and 'flipped' not in cls1[1] and 'flipped' not in cls2[0] and 'flipped' in cls2[1]:
            finding('independent flip cards','opening card 2 closes card 1; only one card can remain flipped')
        else: ok('flip card interaction state observed')

        links=page.locator('[data-testid^="personal-link-"]'); bad=[]
        for i in range(await links.count()):
            a=await links.nth(i).evaluate("e=>({target:e.target,rel:e.rel})")
            if a['target']!='_blank' or 'noreferrer' not in a['rel']: bad.append(a)
        if await links.count()==4 and not bad: ok('personal links target blank and noreferrer')
        else: finding('personal links',json.dumps(bad))
        await page.locator('[data-testid="back-to-top-button"]').scroll_into_view_if_needed(); await page.locator('[data-testid="back-to-top-button"]').click(); await page.wait_for_timeout(700)
        y=await page.evaluate('window.scrollY')
        if y<80: ok('back to top works')
        else: finding('back to top',str(y))
        dups=await page.evaluate("""()=>{let m={};document.querySelectorAll('[data-testid]').forEach(e=>{let k=e.dataset.testid;m[k]=(m[k]||0)+1});return Object.entries(m).filter(x=>x[1]>1)}""")
        if not dups: ok('rendered data-testid values unique')
        else: finding('duplicate data-testid',json.dumps(dups))
        errors=await page.evaluate("""()=>Array.from(document.querySelectorAll('.error,[class*="error"],[id*="error"]')).map(e=>e.textContent).join(', ')""")
        if not errors: ok('no visible error messages')
        else: finding('visible errors',errors)
    except Exception as e:
        print('SCRIPT ERROR:',e); raise
    print(f'RESULT: {sum(results)}/{len(results)} checks passed')
