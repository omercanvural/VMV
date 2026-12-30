"""Browser replay against the archived PyTorch predictions, including every pricing variant."""
from pathlib import Path
import argparse,json,gzip,numpy as np
from playwright.sync_api import sync_playwright
def test(root,browser,screens):
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=browser,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=b.new_page(viewport={'width':1180,'height':940})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(Path(__file__).with_name('Pair-2.4.html').resolve().as_uri())
        page.set_default_timeout(4000)
        def shot(name):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if screens:
                screens.mkdir(exist_ok=True,parents=True)
                page.screenshot(path=screens/(name+'.png'),full_page=True)
        assert not errors,errors
        shot('pair24')
        assert page.inner_text('#counter')=='9 / 72'
        page.select_option('#price','high')
        assert page.locator('#twins .turn').count()==0
        page.select_option('#price','base')
        page.click('#error')
        assert page.locator('#twins .fail').count()>0
        page.click('#liveTab')
        page.click('#start button:nth-child(1)')
        page.click('#restore')
        page.select_option('#epoch','1')
        page.select_option('#form','8')
        shot('words24')
        page.set_viewport_size({'width':345,'height':770})
        shot('mobile24')
        page.click('#pairedTab');page.click('#next');page.select_option('#seed','2402')
        page.set_viewport_size({'width':320,'height':760})
        shot('mobilepair24')
        for seed in ('2401','2402','2403'):
            for kind in ('base','free','high'):
                predicted=page.evaluate("""([s,k])=>db.pairs.map(c=>{const a=pair(db.m[s],k,c);return [a.trace,outcome(a)]})""",[seed,kind])
                known=json.load(gzip.open(root/seed/kind/'paired-results.gz'))
                for j,(got,reference)in enumerate(zip(predicted,known,strict=True)):
                    assert got==[reference['turns'],reference['autonomous']or'Invalid'],(seed,kind,j,got,reference)
        print('All 1296 paired trajectories and outputs match')
        selected=page.evaluate("""()=>db.frames.map(c=>{const a=episode(db.m['2401'],'base',c,c.start.split('').map(Number))
          return [outcome(a),a.route.trace.length+a.effects.reduce((s,x)=>s+x.trace.length,0),a.expected.join('')===c.target]})""")
        for j,(out,count,ok)in enumerate(selected):
            k=1800+j//63;g=(j//9)%7;ex=(j%9)*84+2
            with np.load(root/'2401'/'base'/f'{k}-{g}.npz')as npz:
                expected=npz['out'][ex]
                assert ok and count==npz['turns'][ex] and out==('Invalid'if min(expected)<0 else ''.join(map(str,expected))),(j,out,expected)
        assert not errors,errors
        print('All 504 historical samples match')
        b.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path,nargs='?',default=Path('runs'))
    p.add_argument('--browser');p.add_argument('--screens',type=Path);test(**vars(p.parse_args()))
