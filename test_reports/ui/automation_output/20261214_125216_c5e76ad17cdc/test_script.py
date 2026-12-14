async def run_test(page, output_dir, page_url):
    import json
    results=[]
    def ok(n): results.append(True); print('PASS:',n)
    def finding(n,d): results.append(False); print('FINDING:',n,'—',d)
    async def dom_click(sel):
        await page.locator(sel).evaluate('el=>el.click()')
    try:
        await page.set_viewport_size({'width':1440,'height':1000})
        await page.goto('https://cinematic-memories-26--6sske320.preview.emergentagent.com', wait_until='domcontentloaded')
        await page.wait_for_selector('[data-testid="skip-intro-button"]', timeout=10000)
        await dom_click('[data-testid="skip-intro-button"]'); await page.wait_for_timeout(1100)
        cards=page.locator('[data-testid^="memory-card-"]')
        await cards.first.evaluate('el=>el.click()'); await page.wait_for_timeout(200)
        if await page.locator('[data-testid="memory-lightbox"]').is_visible(): ok('gallery card opens lightbox')
        else: finding('lightbox open','not visible')
        initial=await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        await dom_click('[data-testid="next-memory-button"]'); await page.wait_for_timeout(100)
        nxt=await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        if nxt!=initial: ok('lightbox next changes memory')
        else: finding('lightbox next','caption unchanged')
        await dom_click('[data-testid="previous-memory-button"]'); await page.wait_for_timeout(100)
        prv=await page.locator('[data-testid="memory-lightbox"] h4').inner_text()
        if prv==initial: ok('lightbox previous returns to original')
        else: finding('lightbox previous',f'{initial} -> {prv}')
        await dom_click('[data-testid="close-lightbox-button"]')
        if await page.locator('[data-testid="memory-lightbox"]').count()==0: ok('lightbox closes')
        else: finding('lightbox close','still present')

        await page.locator('[data-testid="open-letter-button"]').evaluate('el=>el.click()'); await page.wait_for_timeout(100)
        if await page.locator('.envelope.is-open').count()==1: ok('letter opens')
        else: finding('letter open','not open')

        fc=page.locator('[data-testid^="flip-card-"]')
        await fc.nth(0).evaluate('el=>el.click()'); await page.wait_for_timeout(100)
        cls1=await fc.evaluate_all('els=>els.map(e=>e.className)')
        await fc.nth(1).evaluate('el=>el.click()'); await page.wait_for_timeout(100)
        cls2=await fc.evaluate_all('els=>els.map(e=>e.className)')
        if 'flipped' in cls1[0] and 'flipped' not in cls1[1] and 'flipped' not in cls2[0] and 'flipped' in cls2[1]:
            finding('independent flip cards','opening card 2 closes card 1; state is exclusive')
        else: ok('flip card state')

        links=page.locator('[data-testid^="personal-link-"]'); bad=[]
        for i in range(await links.count()):
            a=await links.nth(i).evaluate('e=>({target:e.target,rel:e.rel})')
            if a['target']!='_blank' or 'noreferrer' not in a['rel']: bad.append(a)
        if await links.count()==4 and not bad: ok('personal links target blank and noreferrer')
        else: finding('personal links',json.dumps(bad))
        await page.locator('[data-testid="back-to-top-button"]').evaluate('el=>el.click()'); await page.wait_for_timeout(700)
        if await page.evaluate('window.scrollY')<80: ok('back to top works')
        else: finding('back to top',str(await page.evaluate('window.scrollY')))
        dups=await page.evaluate("""()=>{let m={};document.querySelectorAll('[data-testid]').forEach(e=>{let k=e.dataset.testid;m[k]=(m[k]||0)+1});return Object.entries(m).filter(x=>x[1]>1)}""")
        if not dups: ok('rendered data-testid values unique')
        else: finding('duplicate data-testid',json.dumps(dups))
        await page.set_viewport_size({'width':390,'height':844}); await page.reload(wait_until='domcontentloaded'); await page.wait_for_selector('[data-testid="intro-section"]',timeout=10000)
        width=await page.evaluate('document.documentElement.scrollWidth'); viewport=await page.evaluate('window.innerWidth')
        if width<=viewport: ok('mobile has no horizontal overflow')
        else: finding('mobile overflow',f'{width}>{viewport}')
        await dom_click('[data-testid="skip-intro-button"]'); await page.wait_for_timeout(1100)
        if await page.locator('[data-testid="hero-section"]').is_visible(): ok('mobile hero visible after skip')
        else: finding('mobile hero','not visible')
        errors=await page.evaluate("""()=>Array.from(document.querySelectorAll('.error,[class*="error"],[id*="error"]')).map(e=>e.textContent).join(', ')""")
        if not errors: ok('no visible error messages')
        else: finding('visible errors',errors)
    except Exception as e:
        print('SCRIPT ERROR:',e); raise
    print(f'RESULT: {sum(results)}/{len(results)} checks passed')
