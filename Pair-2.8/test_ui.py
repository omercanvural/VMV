"""Optional Chromium test for the interactive results."""
from pathlib import Path
import argparse
from playwright.sync_api import sync_playwright
from build import HERE

def check(browser=None,shots=None):
    with sync_playwright() as driver:
        b=driver.chromium.launch(executable_path=browser,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=b.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((HERE/'Pair-2.8.html').as_uri())
        assert not errors,errors
        for width in [1140,390,320]:
            page.set_viewport_size(dict(width=width,height=1000))
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if shots:
                page.screenshot(path=shots/f'lab{width}.png',full_page=True)
        assert page.evaluate("""()=>data.sessions.every(s=>s.rows.every((r,i)=>{
            pick(s.size,s.key.slice(-1),i+1)
            return $(s.format+'msg').textContent===r.sent && $('cells').textContent.includes(r.received)
             && document.documentElement.scrollWidth<=innerWidth
        }))""")
        assert page.evaluate('failures.length')==6
        for _ in range(7):
            page.click('#next')
            assert page.locator('.fail').count()>0
        for toggle,init in [('q','219.38'),('o','153.33')]:
            page.click('#reset')
            page.click('#'+toggle)
            assert page.inner_text('#pcost')==init
            page.locator('#n').fill('3')
            assert float(page.inner_text('#pcost'))>float(page.inner_text('#jcost'))
            page.locator('#n').fill('4')
            assert float(page.inner_text('#pcost'))<float(page.inner_text('#jcost'))
        assert not errors,errors
        b.close()
        print('96 transfers, 6 paired mismatches, 3 widths and both cost projections passed.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--browser')
    p.add_argument('--shots',type=Path)
    check(**vars(p.parse_args()))
