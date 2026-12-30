"""Optional browser checks for the standalone report."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from build import HERE

def test(browser,screen):
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=browser,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=b.new_page(viewport={'width':1140,'height':1080})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((HERE/'Pair-2.7.html').as_uri())
        assert not errors,errors
        for w in (1140,360,320):
            page.set_viewport_size(dict(width=w,height=970))
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if screen:
                page.screenshot(path=screen/('lab'+str(w)+'.png'),full_page=True)
        assert page.locator('.pips button').count()==96
        assert page.locator('.pips .bad').count()==5
        assert page.evaluate("""()=>d.sessions.every(s=>s.rows.every(r=>{
         select(s.format,s.key[0],r.case)
         return $('wire').textContent===r.teacher && $('status').textContent.startsWith(r.digits+' /')
           && $('cells').textContent.includes(r.learner)
        }))""")
        for _ in range(6):
            page.click('#miss')
            assert '8 / 8' not in page.inner_text('#status')
        page.click('#q')
        assert '3,580' in page.inner_text('#scores')
        page.locator('#n').fill('1')
        assert '531' in page.inner_text('#bars')
        page.click('#o')
        assert '440' in page.inner_text('#bars')
        assert not errors,errors
        b.close()
        print('All 96 rows, 5 errors, both tokenizers and 3 viewport widths passed.')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--browser')
    a.add_argument('--screen',type=Path)
    p=a.parse_args()
    test(p.browser,p.screen)
