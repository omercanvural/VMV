from pathlib import Path
import argparse,csv,json
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
def exercise(root,browser,screens):
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=browser,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=b.new_page(viewport={'width':1180,'height':1000})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((HERE/'Pair-2.6.html').as_uri())
        page.set_default_timeout(3500)
        def shot(name):
            assert not errors,errors
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if screens:
                screens.mkdir(exist_ok=True,parents=True)
                page.screenshot(path=screens/(name+'.png'),full_page=True)
        shot('desktop')
        assert page.text_content('#out')=='db'and page.text_content('#plain')=='dd'
        page.click('#prev');page.click('#next')
        page.get_by_text('Reverse memory',exact=True).click()
        for depth in ('4','32','1024'):
            page.select_option('#depth',depth)
            assert page.inner_text('#peak').replace(',','')==depth
        page.select_option('#seed','2603')
        page.set_viewport_size({'width':355,'height':820});shot('reverse')
        page.get_by_text('Branch test',exact=True).click()
        assert page.is_visible('#display')
        page.set_viewport_size({'width':320,'height':750});shot('mobile')
        page.fill('#wire','Y0bcb');page.click('#run')
        assert page.is_visible('#error')
        page.fill('#wire','Y0bacab');page.click('#run')
        assert page.text_content('#out')=='cb'
        with (root/'mixed.csv').open()as f:rows=list(csv.DictReader(f))
        wires=[r['expr']+'0'+r['initial']+r['frames']for r in rows]
        for s in ['2601','2602','2603']:
            predictions=page.evaluate('([s,w])=>w.map(v=>run(v,readers[s],false).out)',[s,wires])
            assert predictions==[r[s]for r in rows]
        malformed=json.loads((root/'controls.json').read_text())['malformed']
        assert page.evaluate("""a=>a.every(w=>{try{run(w,readers[2601]);return false}catch{return true}})""",malformed)
        assert not errors,errors
        print('Browser agrees on',len(rows)*3,'traces and rejects',len(malformed),'malformed cases')
        b.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path,nargs='?',default=HERE/'runs')
    p.add_argument('--browser');p.add_argument('--screens',type=Path)
    exercise(**vars(p.parse_args()))
