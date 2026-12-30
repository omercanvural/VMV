"""Embed the measured word and route predictions and trained comparison weights."""
from vmv26 import *
def build(root):
    models={}
    for seed in [2601,2602,2603]:
        d=json.loads((root/f'{seed}.json').read_text())
        models[seed]={k:d[k]for k in ['word','routes','branch']}|dict(weights=d['gate']['weights'])
    base=Path(__file__).resolve().parent
    html=(base/'lab.template').read_text().replace('/*DATA*/',json.dumps(models,separators=(',',':'))).replace('/*CODE*/',(base/'lab.js').read_text())
    (base/'Pair-2.6.html').write_text(html)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path,nargs='?',default=RUNS)
    build(**vars(p.parse_args()))
