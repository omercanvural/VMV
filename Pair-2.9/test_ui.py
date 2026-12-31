"""Optional interaction tests for the offline research viewer."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from study import HOME


def check(browser=None, shots=None):
    with sync_playwright() as driver:
        b = driver.chromium.launch(executable_path=browser, args=['--no-sandbox', '--disable-dev-shm-usage'])
        page = b.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto((HOME/'Pair-2.9.html').as_uri())
        assert not errors, errors
        for width in (1140, 390, 320):
            page.set_viewport_size(dict(width=width, height=1000))
            if shots:
                page.screenshot(path=shots/f'lab{width}.png', full_page=True)
            for condition in ('secondary','primary'):
                page.click('#'+condition)
                assert page.evaluate("""()=>pairs.length===200 && pairs.every((p,i)=>{
                    show(i)
                    return document.documentElement.scrollWidth<=innerWidth &&
                    p.rows.every((r,k)=>{
                      const card=$(F[k])
                      const messages=card.querySelectorAll('.rule')
                      const grids=card.querySelectorAll('.data')
                      return messages[0].textContent===r.draft && messages[1].textContent===r.sent &&
                        grids[1].textContent===p.t.gold && grids[grids.length-1].textContent===output(r)
                    })
                })""")
                page.click('#edit')
                assert page.evaluate('patched(pairs[idx])')
                page.click('#next')
                assert page.evaluate('missed(pairs[idx])')
                for encoding in ('qwen','o200k'):
                    page.click('#'+encoding)
                    for _ in range(2):
                        page.click('#setup')
                        assert page.evaluate("""()=>F.every((f,i)=>{
                            const c=S[f].costs[tok][stage][$('setup').checked?'total':'usage']
                            return $('ledger').lastChild.children[i+1].textContent===n(c)
                        })""")
        page.select_option('#batch', '4')
        page.select_option('#direction', 'gpt-6.2-sol')
        page.click('#dots button:nth-child(3)')
        assert page.evaluate('idx===162')
        assert not errors, errors
        b.close()
        print('All 400 handoffs in both conditions, cost settings and three widths passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--browser')
    parser.add_argument('--shots', type=Path)
    check(**vars(parser.parse_args()))
