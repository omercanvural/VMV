"""End-to-end checks for the offline file, embedded inference and controls."""
from assess import *
from playwright.sync_api import sync_playwright
def audit_ui(opt):
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=opt.browser)
        page=b.new_page(viewport=dict(width=1280,height=1100))
        errs=[]
        page.on('pageerror',lambda err:errs.append(str(err)))
        page.goto((BASE/'Pair-2.1.html').as_uri())
        assert not errs,errs
        if opt.screens:
            page.screenshot(path=opt.screens/'wide21.png',full_page=True)
            page.set_viewport_size(dict(width=390,height=920))
            page.screenshot(path=opt.screens/'phone21.png')
        assert page.locator('#old').inner_text()=='111221' and page.locator('#help').inner_text()=='010000'
        page.locator('#digits button').first.click()
        assert page.locator('#digits button').first.inner_text()=='0'
        page.locator('#next').click()
        assert page.locator('#msg').inner_text()=='g108v'
        page.locator('#reset').click()
        assert page.locator('#msg').inner_text()=='q130v'
        page.locator('#num').press('End')
        assert '10,000'in page.locator('#length').inner_text()
        n=0
        for k in SEEDS:
            page.locator('#line').select_option(str(k))
            net=load(datafile(k,'V2.npz'));d=opt.root/str(k)
            for m in ('free','guard','extended'):
                page.locator(f'[data-mode="{m}"]').click()
                g=world(256)['test']if m!='extended'else [np.array(x)for x in read(d/'novel.json')]
                s,y=context(np.vstack(g),np.random.default_rng(k))
                x=raw(read(d/f'{m}-wire.json')['messages'])
                old=observe(net,x,s)[0].argmax(2)
                got=page.evaluate('states=>states.map((s,i)=>predict(i,s))',s.tolist())
                cast=lambda a:[''.join(map(str,r))for r in a]
                assert got==list(map(list,zip(cast(y),cast(old),cast(y),cast(y)))),(k,m)
                n+=len(got)
        for w in (1280,1024,943,930,725,630,420,390,360,320):
            page.set_viewport_size(dict(width=w,height=900))
            assert page.evaluate('document.documentElement.scrollWidth')==w,w
        assert not errs,errs
        print('Verified',n,'examples across all lines, each with three reader predictions.')
        b.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=BASE/'runs')
    p.add_argument('--browser');p.add_argument('--screens',type=Path)
    audit_ui(p.parse_args())
