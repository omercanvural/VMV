"""Compare browser inference against actual word and grammar dialogue records."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import numpy as np,argparse
def exercise(root,browser,screens):
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=browser,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=b.new_page(viewport={'width':1150,'height':980})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(Path(__file__).with_name('Pair-2.5.html').resolve().as_uri())
        page.set_default_timeout(4000)
        def shot(name):
            assert not errors,errors
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if screens:
                screens.mkdir(exist_ok=True,parents=True)
                page.screenshot(path=screens/(name+'.png'),full_page=True)
        shot('large')
        page.click('#next');page.click('#prev')
        page.click('#initial button:nth-child(2)');page.click('#reset')
        page.click('#full');assert page.is_disabled('#gen')
        page.click('#full');page.select_option('#reader','1');page.select_option('#line','6')
        page.locator('#gen').fill('8');page.click('#reverse')
        page.set_viewport_size({'width':360,'height':770});shot('small')
        page.set_viewport_size({'width':320,'height':770});shot('narrow')
        cases=page.evaluate("""()=>db.examples.map((c,j)=>[c.g,c.i])""")
        count=0
        for seed in [2401,2402,2403]:
            got=page.evaluate("""s=>db.examples.map((c,j)=>{
              const genes=['0'.repeat(16),'2'.repeat(16),...db.gene.map(v=>v[c.g]),...db.gene.map(v=>v[8])]
              return genes.map(h=>{const a=test(db.reader[s],j,c.s,h,false)
                return [a.result,a.target,a.turns,a.cost]})})""",str(seed))
            for (g,i),trial in zip(cases,got,strict=True):
                with np.load(root/'evolution'/f'{seed}-{g}.npz')as z:
                    target=''.join(map(str,z['target'][i]));turns=z['w'][:,i]+z['q'][:,i];out=z['pred'][:,i]
                    for k,(pred,ref,q,cost)in enumerate(trial):
                        assert pred==''.join(map(str,out[k])) and ref==target and q==turns[k],(seed,g,i,k,pred,ref,q,turns[k])
                        count+=1
        assert not errors,errors
        print('Browser matches',count,'saved examples')
        b.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--browser');p.add_argument('--screens',type=Path)
    exercise(**vars(p.parse_args()))
