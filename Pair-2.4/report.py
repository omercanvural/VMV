"""Aggregate complete runs. Every seed counts equally on the paired tasks."""
from game import *
from run import SEEDS,PRICES
from evaluate import savecsv
from collections import Counter
import argparse,csv
def table(path):
    with path.open()as f:return [{k:int(v)for k,v in a.items()}for a in csv.DictReader(f)]
def tally(rows,keys):
    return {k:sum(t[k]for t in rows)for k in keys}
def collect(root):
    cases=readz(DATA/'paired.gz')
    totals={};by=[];history=[];overall=[];training=[];metrics=[]
    for seed in SEEDS:
        src=root/str(seed)
        outputs=read(src/'acquire.json')
        for price in PRICES:
            dest=src/price
            rows=table(dest/'historical.csv')
            s=read(dest/'metrics.json')
            for g in sorted({t['generation']for t in rows}):
                r=[t for t in rows if t['generation']==g];assert len(r)==8
                history.append(dict(seed=seed,price=price,generation=g,**tally(r,list(r[0])[2:])))
            for t in s['tests']:metrics.append(dict(seed=seed,price=price,**{k:v for k,v in t.items()if k!='hist'}))
            paired=readz(dest/'paired-results.gz')
            assert len(paired)==144
            for i,r in enumerate(paired):
                by.append(dict(seed=seed,price=price,trial=i,values=cases[i]['values'],route=cases[i]['route'],**{k:' '.join(r[k])if k=='turns'else r[k] for k in r if k not in ('index','decisions')}))
            p=s['paired']
            overall.append(dict(seed=seed,price=price,**p['autonomous'],requests=p['exchanges'],complete=p['full_questions'],invalid=p['invalid'],supplied=p['supplied']['correct'],blind=p['blind']['correct'],swapped=p['swapped']['correct']))
        logs=read(src/'base.json')['train']
        learning={}
        for stage,tr in [('acquire',outputs),('questions',logs)]:
            for mode in ['word','grammar']:
                steps=[t for t in tr if t['mode']==mode]
                learning[stage+'_'+mode]=dict(first95=next((t['examples']for t in steps if t['exact']>=.95),None),
                        last=steps[-1]['exact'],examples=steps[-1]['examples'],cpu_s=steps[-1]['cpu_seconds'])
        training.append(dict(seed=seed,params=read(src/'environment.json')['parameters'],production_cpu=sum(t['cpu_s']for t in learning.values()),curves=learning))
    prior=readz(DATA/'prior.gz')
    for t,logs in prior.items():
        r=logs['compact']
        assert len(r)==len(cases) and all(a['gold']==b['target']for a,b in zip(r,cases))
        totals[t]=dict(correct=sum(a['gold']==a['answer']for a in r),pairs=sum(all(a['gold']==a['answer']for a in r[j:j+2])for j in range(0,144,2)),
           logical_tokens=sum(a['input_tokens']+a['output_tokens'] for a in r))
    for name,r in [('generations',history),('paired',by),('prices',overall),('tests',metrics)]:savecsv(root/(name+'.csv'),r)
    for price in PRICES:
        a=[t for t in overall if t['price']==price]
        g=[t for t in history if t['price']==price and t['generation']==6]
        totals[price]=dict(paired=tally(a,list(a[0])[2:]),latest=tally(g,list(g[0])[3:]))
    old=[t for t in history if t['price']=='base']
    totals['generations']=[tally([t for t in old if t['generation']==g],['n','correct','total','baseline','invalid'])for g in range(7)]
    totals['all']=tally(old,list(old[0])[3:])
    totals['training']=training
    totals['split']={k:{n:len(t)for n,t in part.items()}for k,part in corpus().items()}
    dump(root/'summary.json',totals)
    return totals
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path,nargs='?',default=Path('runs'))
    print(json.dumps(collect(a.parse_args().root),indent=1))
