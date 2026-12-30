"""Browser checks. Supply --browser to use an existing Chromium executable."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser()
ap.add_argument('--browser');ap.add_argument('--screens',type=Path);ap.add_argument('--all',action='store_true')
a=ap.parse_args()
with sync_playwright()as pw:
    browser=pw.chromium.launch(executable_path=a.browser,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1200,'height':960})
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(Path(__file__).resolve().with_name('Pair-2.2.html').as_uri())
    page.set_default_timeout(2500)
    def shot(name):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if a.screens:
            a.screens.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=a.screens/(name+'.png'),full_page=True)
    shot('start22')
    assert page.locator('#ask').inner_text().startswith('Ask 014')
    page.click('#ask')
    assert page.inner_text('#steps')=='e → w' and page.inner_text('#hits')=='4 / 4 exact'
    shot('reveal22')
    page.click('#cold');page.click('#ask')
    assert page.locator('#checks').is_hidden() and page.inner_text('#ask').startswith('Ask 234')
    page.click('#ask')
    assert page.inner_text('#hits')=='4 / 4 exact'
    page.set_viewport_size({'width':360,'height':780})
    shot('mobile22')
    page.click('#next');page.click('#seen');page.click('#ask')
    assert page.inner_text('#steps')=='l → r → q'
    page.click('#prev');page.select_option('#line','1807');page.select_option('#reader','B6')
    page.click('#ask')
    assert page.inner_text('#hits')=='4 / 4 exact'
    page.click('#restart')
    assert page.locator('#checks').is_hidden()
    page.evaluate("index=db.lines[1807].readers.B6.rows.findIndex(t=>!t[4]); reset()")
    page.click('#ask')
    assert page.inner_text('#score').startswith('0 exchanges') and page.inner_text('#hits')=='4 / 4 exact'
    page.set_viewport_size({'width':320,'height':720})
    shot('narrow22')
    assert not errors,errors
    if a.all:
        for k in range(1800,1808):
            count=page.evaluate("""k=>{
              let n=0
              for(const tag of Object.keys(db.lines[k].readers)){
                for(let j=0;j<235;j++){
                  select(k,tag,j)
                  const [f,t,s,v,q,path,tests,cost]=trial
                  const seen=evidence(f,t,s,v),a=question(seen)
                  const trace=a?a+'.'+turn(seen,a,active):''
                  const cold=evidence(f)
                  for(let m=0;m<2;m++)turn(cold,question(cold),active)
                  const [p,w]=search(seen)
                  if(digits(seen)!==digits(cold)||trace!==q||spell(p)!==path||w!==cost)throw Error('Mismatch '+[k,tag,j])
                  for(const [text,x,y]of tests)if(run(f,text,x,p)!==y)throw Error('Transfer failed')
                  n++
                }
              }
              return n
            }""",k)
            print('Passed',k,count,flush=True)
    browser.close()
    print('Browser tests passed')
