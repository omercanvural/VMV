from playwright.sync_api import sync_playwright
from pathlib import Path
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('--browser');ap.add_argument('--screens',type=Path);ap.add_argument('--preview',action='store_true')
a=ap.parse_args()
with sync_playwright()as pw:
    browser=pw.chromium.launch(executable_path=a.browser,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1210,'height':1060})
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto(Path(__file__).resolve().with_name('Pair-2.3.html').as_uri())
    page.set_default_timeout(3000)
    def shot(name):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if a.screens:
            a.screens.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=a.screens/(name+'.png'),full_page=True)
    assert not errors,errors
    assert page.inner_text('#message')=='q074v'
    shot('start23')
    page.click('#ask')
    assert page.inner_text('#result')==page.inner_text('#target')=='300000'
    page.click('#shifted');page.click('#ask')
    assert page.inner_text('#result')==page.inner_text('#target')
    page.click('#stable');page.select_option('#jump','2')
    page.click('#ask');page.click('#ask')
    assert page.inner_text('#result')==page.inner_text('#target')
    shot('after23')
    page.set_viewport_size({'width':360,'height':800})
    shot('mobile23')
    page.select_option('#line','1807');page.select_option('#jump','8')
    page.click('#next');page.click('#prev');page.click('#again')
    page.set_viewport_size({'width':320,'height':760})
    shot('narrow23')
    for k in range(1800,1808):
        assert page.evaluate("""k=>{
            for(let i=0;i<756;i++){
                const a=openTrial(k,i),b=solve(a)
                const row=a.row
                if(b.answer!==row[2]||b.route!==row[5]||a.basic!==row[3]||a.mapped!==row[4]||a.native!==row[6]||a.target!==row[2])throw Error('Mismatch '+k+' '+i)
                const v=openTrial(k,i,true)
                if(solve(v).answer!==v.target)throw Error('Shift mismatch')
            }
            return true
        }""",str(k))
    if not a.preview:
        page.click('#qwen')
        for m in ['q4','q8']:
            page.select_option('#precision',m)
            for f in ['blind','compact','expanded','route']:
                page.select_option('#format',f)
                page.click('#qnext');page.click('#qprev')
                assert page.locator('#twins .panel').count()==2
        shot('qmobile23')
        page.set_viewport_size({'width':1210,'height':800});shot('qdesktop23')
    assert not errors,errors
    browser.close()
    print('Verified 6048 commands with original and shifted routing, responsive layout and controls')
