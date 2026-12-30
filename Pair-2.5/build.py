from encoding25 import *
from evolution import cohorts
from strings25 import language
import json,argparse
def make(root):
    models={}
    for seed in SEEDS:
        model=load(root,seed)
        models[seed]={k:{name:v.detach().tolist()for name,v in getattr(model,k).state_dict().items()}for k in ('body','policy')}
    lineage=[['0'*16]for _ in range(8)]
    for r in game.read(root/'evolution/selection.json'):
        lineage[r['line']].append(r['candidates'][r['winner']])
    examples=[]
    for g,route,tab,state in cohorts():
        for idx in range(3,len(route),32*7):
            r=route[idx].tolist();s=state[idx].tolist()
            functions=[w for w in tab[idx].tolist()if w[0]>=0]
            names=[word(a*4+b+1,c*4+d+1)for a,b,c,d in functions]
            examples.append(dict(g=g,i=idx,names=names,s=s,route=r,tables=functions,answers=language(r)))
    db={'reader':models,'gene':lineage,'examples':examples,'roots':ROOTS}
    html=(HERE/'lab.template').read_text().replace('/*JSON*/',json.dumps(db,separators=(',',':'))).replace('/*LAB*/',(HERE/'lab.js').read_text())
    (HERE/'Pair-2.5.html').write_text(html)
    print(len(examples),len(html))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);make(ap.parse_args().root)
