"""Offline field guide UI and download smoke tests. Requires Playwright."""
import json,struct,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

def verify(html,chrome):
    with sync_playwright() as app:
        browser=app.chromium.launch(executable_path=chrome,args=['--no-sandbox','--disable-gpu'])
        page=browser.new_page(viewport={'width':1340,'height':890},accept_downloads=True)
        page.set_default_timeout(12000)
        errors=[]
        page.on('pageerror',lambda e:(print('JS error',str(e),flush=True),errors.append(str(e))))
        page.on('request',lambda r:errors.append(r.url) if r.url.startswith(('https:','http:')) else None)
        page.goto(Path(html).resolve().as_uri())
        head=page.locator('#specimen h2')
        # Bundled 6.8 release. Updater builds with inserted slots have separate tests.
        def tab(key):return page.locator('[data-tab='+key+']')
        def population(key):return int(tab(key).locator('span').inner_text().replace(',',''))
        def select(key):
            tab(key).click()
            n=population(key)
            if n:expect(page.locator('#count')).to_contain_text(f'of {n:,}')
            else:expect(page.locator('#none')).to_be_visible()
        def compare(key):
            page.click('#reset')
            select(key)
            page.click('.edition')
            expect(page.locator('#revision')).to_be_visible()
            expect(page.locator('#versions .ver')).to_have_text(['6.7','6.8'])
            expect(page.locator('#editionTitle')).to_have_text(head.inner_text())
            expect(page.locator('#versions .canvasFrame canvas')).to_have_count(2 if key!='special68' else 1)
            if key=='special68':
                expect(page.locator('#versions .ascii .glyph')).to_be_visible()
            else:
                # Verify both canvases against the actual before/after records.
                assert page.evaluate('''() => {
                    const shown=[...document.querySelectorAll('#versions .canvasFrame canvas')];
                    const expected=[edition.review68.before,db.art[edition.tile]];
                    return expected[0]!==expected[1]&&shown.every((canvas,j)=>{
                      const data=canvas.getContext('2d').getImageData(0,0,16,16).data;
                      return [...expected[j]].every((c,n)=>{
                        const rgb=parseInt(db.hex[c.charCodeAt(0)-65],16);
                        return (data[4*n]<<16|data[4*n+1]<<8|data[4*n+2])===rgb
                      })
                    })
                }''')
            if key=='refined':
                page.click('#verdict .reviewScore summary')
                expect(page.locator('#verdict .reviewScore tbody tr')).to_have_count(5)
                assert page.evaluate('''() => {
                    const body = document.querySelector('#verdict .reviewScore tbody');
                    const total = document.querySelector('#verdict .reviewScore tfoot tr');
                    return [1,2].every(j=>[...body.rows].reduce((t,row)=>t+Number(row.cells[j].textContent),0)===Number(total.cells[j].textContent))
                           &&Number(total.cells[2].textContent)>Number(total.cells[1].textContent);
                }''')
            page.click('#versionMask')
            expect(page.locator('#versionMask')).to_have_text('Show colors')
            page.keyboard.press('Escape')
            expect(page.locator('#revision')).not_to_be_visible()
        expect(page.locator('.edition')).to_be_visible(timeout=30000)
        assert population('all')==population('drawn')==49673 and population('missing')==0
        assert population('refined')+population('retained')==22077
        assert population('refined')>1 and population('retained')>0
        assert population('special68')==95 and population('heritage68')>0
        corrected=page.evaluate("R.filter(r=>r[7].includes('corrected')).length")
        assert population('new')==sum(population(k) for k in ['refined','special68','heritage68'])+corrected
        for key in ('refined','heritage68','special68'):compare(key)
        page.click('#reset')
        select('retained')
        expect(page.locator('.versNote')).to_contain_text('Retained from 6.7')
        expect(page.locator('.edition')).to_have_count(0)
        page.click('.versNote .reviewScore summary')
        totals=page.locator('.versNote .reviewScore tfoot td').all_text_contents()
        assert len(totals)==2 and totals[0]==totals[1]
        page.click('#reset')
        select('new')
        expect(page.locator('.edition')).to_be_visible()
        names=page.locator('.card .caption').all_text_contents()
        page.keyboard.press('v')
        expect(page.locator('#editionTitle')).to_have_text(names[0])
        page.keyboard.press('ArrowRight')
        expect(page.locator('#versionCount')).to_contain_text('2 of ')
        expect(page.locator('#editionTitle')).to_have_text(names[1])
        page.click('#prevVer')
        expect(page.locator('#prevVer')).to_be_disabled()
        page.click('#nextVer')
        expect(page.locator('#versionCount')).to_contain_text('2 of ')
        page.click('#closeVersion')
        expect(head).to_have_text(names[1])
        page.click('#reset')
        if corrected:
            page.select_option('#evidence','corrected')
            page.fill('#q','rainbow ogre')
            expect(head).to_have_text('rainbow ogre')
            page.click('.edition')
            expect(page.locator('#versionStatus')).to_have_text('Corrected in 6.8')
            page.click('#closeVersion')
            page.click('#reset')
        page.fill('#q','Medusa')
        expect(head).to_have_text('Medusa')
        expect(page.locator('.brief')).to_contain_text('Fixed portrait')
        expect(page.locator('.edition')).to_have_count(0)
        page.click('#reset')
        expect(page.locator('.card')).to_have_count(24)
        page.fill('#q','#38983')
        expect(head).to_have_text('mage')
        page.click('.pairView');expect(page.locator('#duo')).to_be_visible()
        expect(page.locator('#both canvas')).to_have_count(8)
        expect(page.locator('#both')).to_contain_text('bard')
        page.click('#done')
        page.click('.mask');expect(page.locator('.mask')).to_have_text('Show colors')
        page.locator('.compare').first.click();expect(head).to_have_text('bard')
        page.click('.mask');expect(page.locator('.mask')).to_have_text('Silhouette')
        page.click('#reset');page.click('[data-tab=new]')
        expect(page.locator('#count')).to_contain_text('of '+format(population('new'),','))
        for tag,n in [('portrait','8,330'),('myth','5,376'),('element','8,493'),('oddity','4,682'),('people','6,144'),('undead','9,388'),('fauna','6,545')]:
            page.click('[data-tab='+tag+']');expect(page.locator('#count')).to_contain_text('of '+n)
        page.select_option('#family','ant')
        expect(page.locator('#count')).to_contain_text('of 705')
        page.select_option('#family','')
        page.fill('#pages .jump','273');page.press('#pages .jump','Enter')
        expect(page.locator('.card')).to_have_count(17)
        page.fill('#pages .jump','999');page.press('#pages .jump','Enter')
        expect(page.locator('#pages .jump')).to_have_value('273')
        page.click('[data-tab=pilot]')
        expect(page.locator('#count')).to_contain_text('of 93')
        for _ in range(3):page.click('#pages button:last-child')
        expect(page.locator('.card')).to_have_count(21)
        page.click('#reset')
        for word,name in [('plof anje','plof anje'),('monitor glitch','monitor glitch'),('#0','small ant'),('gakcoin','gakcoin')]:
            page.fill('#q',word);expect(head).to_have_text(name)
            if name=='monitor glitch':expect(page.locator('.brief')).to_contain_text('scramble')
        page.locator('#specimen details:last-child summary').click()
        expect(page.locator('#specimen details:last-child')).to_contain_text('spawns with sling')
        for title in ('Save record','Save PNG'):
            with page.expect_download() as d:page.get_by_text(title,exact=True).click()
            data=d.value.path().read_bytes()
            if title=='Save PNG':
                assert data[:4]==b'\211PNG' and struct.unpack('>II',data[16:24])==(16,16)
            else:
                m=json.loads(data)
                assert m['name']=='gakcoin' and 'SLING' in m['gear'] and m['tile']
        page.click('#reset');page.click('[data-tab=people]')
        page.fill('#q','werewolf');expect(head).to_have_text('werewolf')
        page.locator('.compare').filter(has_text='See animal form').click()
        expect(page.locator('.compare').filter(has_text='See human form')).to_be_visible()
        page.click('#reset')
        page.fill('#q','AD_FIRE')
        expect(page.locator('#specimen')).to_contain_text('AD_FIRE')
        page.fill('#q','<img onerror=boom>')
        expect(page.locator('#none')).to_be_visible()
        page.click('#reset');page.select_option('#family','worm_tail')
        select('missing')
        expect(page.locator('#none')).to_be_visible()
        page.click('#reset');page.select_option('#phase','8')
        expect(page.locator('#count')).to_contain_text('of 96')
        page.click('#reset');page.select_option('#evidence','flag')
        expect(page.locator('#count')).to_contain_text('of 13')
        page.click('#audit');expect(page.locator('#info')).to_be_visible();page.click('#close')
        page.click('#reset')
        page.fill('#q','#49672');expect(page.locator('.card')).to_have_count(1)
        expect(page.locator('.portrait')).to_contain_text('#49672')
        page.click('#reset')
        for width in [1600,1175,1024,910,768,390,355,320]:
            page.set_viewport_size({'width':width,'height':820})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
            assert page.evaluate('''() => [...document.querySelectorAll('#tabs button')].every(b=>b.scrollWidth<=b.clientWidth+2)'''),width
            page.click('.edition')
            assert page.evaluate('''() => {const d=document.querySelector('#revision');return d.scrollWidth<=d.clientWidth+2}'''),width
            page.click('#closeVersion')
        caption=page.locator('.card .caption').nth(2).inner_text()
        page.locator('.card').nth(2).click()
        expect(head).to_have_text(caption)
        page.click('.back')
        page.get_by_role('button',name='More collections').click()
        page.wait_for_function("document.querySelector('.otherTabs').scrollLeft>0")
        page.click('[data-tab=people]')
        expect(page.locator('#count')).to_contain_text('of 6,144')
        page.click('[data-tab=special68]')
        page.fill('#q','The dragon breath hits percenti!')
        expect(head).to_have_text('The dragon breath hits percenti!')
        page.click('.edition')
        expect(page.locator('#versionNav')).not_to_be_visible()
        expect(page.locator('#versions .ascii .glyph')).to_be_visible()
        assert page.evaluate('''() => {const d=document.querySelector('#revision');return d.scrollWidth<=d.clientWidth+2}''')
        page.click('#closeVersion')
        assert not errors,errors
        browser.close()
        print('PASS guide offline search, 6.7 and 6.8 pixel comparisons, 22,077 reviewed entries and selection scores, 95 special records, 8,330 fixed portraits, alternate forms, side-by-side view, pagination, late records, color toggle, comparisons, evidence, JSON and PNG exports, 8 viewport sizes.')
if __name__=='__main__':verify(sys.argv[1],sys.argv[2])
