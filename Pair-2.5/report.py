"""Rebuild aggregate findings from per-reader trials. Check against archived 2.4 counts."""
import argparse,csv,json
from pathlib import Path
SEEDS=[2401,2402,2403]
def read(path):
    with path.open()as f:return list(csv.DictReader(f))
def sums(rows,fields):
    return {k:sum(int(r[k])for r in rows)for k in fields.split()}
def report(root,check=False):
    d={};old=Path(__file__).resolve().parent/'upstream/old'
    save={}
    for name in ['historical','novel','paired']:
        save[name]=[dict(seed=s,**r)for s in SEEDS for r in read(root/str(s)/(name+'.csv'))]
    fields='n correct invalid all_grammar cold cold_ok words words_ok word_queries grammar_queries exchanges question_tokens'
    for name in ['historical','novel']:
        d[name]={k:sums([a for a in save[name]if a['method']==k],fields+(' command_o command_q wire_o wire_q' if name=='historical'else '')) for k in ['original','split','named']}
    d['paired']={}
    for k in ['old','new']:
        r=[a for a in save['paired'] if a['kind']==k]
        correct=[a['target']==a['prediction']for a in r]
        d['paired'][k]=dict(n=len(r),correct=sum(correct),pairs=sum(a and b for a,b in zip(correct[::2],correct[1::2])),
            supplied=sum(a['supplied']==a['target']for a in r),swapped=sum(a['swapped']==a['target']for a in r),
            blank=sum(a['blank']==a['target']for a in r),requests=sum(int(a['exchanges'])for a in r))
    d['generation']=[]
    for s in SEEDS:
        for g in range(7):
            rows=[r for r in save['historical'] if r['seed']==s and int(r['generation'])==g]
            for k in ['original','split','named']:
                row=sums([a for a in rows if a['method']==k],fields+' command_o command_q wire_o wire_q')
                d['generation'].append(dict(seed=s,g=g,method=k,**row))
                if k=='original':
                    oldrow=next(a for a in read(old/'generations.csv') if int(a['seed'])==s and int(a['generation'])==g and a['price']=='base')
                    assert int(oldrow['correct'])==row['correct'] and int(oldrow['total'])==row['exchanges']
        matched=next(a for a in save['novel']if a['seed']==s and a['method']=='original')
        prev=json.loads((old/'challenge.json').read_text())['seeds'][str(s)]['joint']
        assert int(matched['correct'])==prev['correct'] and int(matched['exchanges'])==prev['requests']
    folds=[r for f in range(8)for r in json.loads((root/'folds'/f'{f}.json').read_text())]
    d['folds']={k:sums([r for r in folds if r['kind']==k],'held novel_masks correct positions')for k in ['old','new']}
    ev=[dict(seed=s,**r)for s in SEEDS for r in read(root/'evolution'/f'{s}.csv')]
    def count(rows):return sums(rows,'n correct words complete partial anonymous word_questions grammar_questions invalid exchanges wire')
    d['evolution']={k:count([a for a in ev if a['method']==k])for k in ['founder','evolved','final','full']}
    d['cohorts']=[count([a for a in ev if a['method']=='evolved'and int(a['g'])==g])for g in range(1,9)]
    d['newcomers']=count([a for a in ev if a['method']=='evolved'and a['seed']!=2401])
    d['training']=[]
    for seed in SEEDS:
        p=root/str(seed)
        logs=json.loads((p/'acquire.json').read_text());ctrl=json.loads((p/'base.json').read_text())['train']
        cpu=sum(a['cpu_seconds'] for a in logs+ctrl if a['step']==1200)
        d['training'].append(dict(seed=seed,cpu_s=cpu,parameters=json.loads((p/'environment.json').read_text())['parameters']))
    d['strings']=json.loads((root/'strings.json').read_text())
    if check:assert d==json.loads((root/'summary.json').read_text())
    else:
        (root/'summary.json').write_text(json.dumps(d,indent=2)+'\n')
        with (root/'folds.csv').open('w')as f:
            w=csv.DictWriter(f,fieldnames=list(folds[0]),lineterminator='\n');w.writeheader();w.writerows(folds)
    for name in ['historical','novel','evolution']:
        for k,a in d[name].items():
            print(name,k,a['correct'],a['n'],a['invalid'],*[round(a[t]/a['n'],4) for t in ['exchanges','wire_o','wire_q','wire','word_queries','grammar_queries']if t in a])
    print(d['paired'],d['training'],d['folds'],d['newcomers'])
    print([(round(r['complete']/r['words'],4),round(r['exchanges']/r['n'],4),r['correct'],r['n'])for r in d['cohorts']])
    return d
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--check',action='store_true')
    report(**vars(p.parse_args()))
