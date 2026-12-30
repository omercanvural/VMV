"""Embed learned weights and test environments in a self-contained offline lab."""
from evaluate import *
from report import table
def frames():
    data=[]
    for k in range(1800,1808):
        for g in range(7):
            p,s,cmd,mask,tab,routes=arrange(k,g)
            for idx in range(2,756,84):
                n=int(mask[idx].sum())
                spell=lambda v:''.join(SYMBOLS[j]for j in v if j)
                data.append(dict(line=k,generation=g,message=spell(cmd[idx]),words=[SYMBOLS[j]for j in cmd[idx,:n]],
                    start=code(s[0,idx]),route=code(routes[idx]),tables=tab[idx,:n].tolist(),
                    target=code(TABLE[p[idx],s[0,idx]])))
    return data
def data_for_lab(root):
    prior=readz(DATA/'prior.gz')
    qs=readz(DATA/'paired.gz')
    for i,c in enumerate(qs):
        c['q4']=prior['q4']['compact'][i]['answer'];c['q8']=prior['q8']['compact'][i]['answer']
    db=dict(pairs=qs,frames=frames(),missing=read(root/'challenge.json')['unseen'],m={})
    for seed in SEEDS:
        d=root/str(seed)
        out={}
        for price in PRICES:
            model=agent_from(d,price)
            if price=='base':out['body']={k:v.tolist()for k,v in model.body.state_dict().items()}
            out[price]={k:v.tolist()for k,v in model.policy.state_dict().items()}
        out['scores']={p:read(d/p/'metrics.json')['paired']for p in PRICES}
        out['epochs']=[]
        for g in range(7):
            rows=[v for v in table(d/'base'/'historical.csv')if v['generation']==g]
            out['epochs'].append(sum(t['correct']for t in rows)/sum(t['n']for t in rows))
        db['m'][seed]=out
    return db
def build(root):
    db=data_for_lab(root)
    html=(ROOT/'lab.template').read_text().replace('/*DATA*/',json.dumps(db,separators=(',',':'))).replace('/*SCRIPT*/',(ROOT/'lab.js').read_text())
    dest=ROOT/'Pair-2.4.html';dest.write_text(html)
    print('Wrote',dest.name,dest.stat().st_size)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('root',nargs='?',type=Path,default=Path('runs'));build(ap.parse_args().root)
