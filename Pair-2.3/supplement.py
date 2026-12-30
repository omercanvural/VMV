"""Audit follow-up prompts and online transcripts and compute their scores."""
from interactive import consume
from control import control_prompt
from prompting import instruction,tab
from study import *
from collections import Counter
def supplemental(root):
    d=root/'q4'
    cases=read(d/'cases.json')
    by={}
    for kind in ('raw','short'):
        rows=rdz(d/(kind+'.json.gz'))
        assert len(rows)==108 and set(r['idx']for r in rows)==set(range(108,144))
        for row in rows:
            r=cases[row['idx']]
            assert instruction(r,row['step'],kind)in row['prompt']
            assert row['gold']==([q for q,a in r['turns']]+['0'])[row['step']]
        by[kind]=tab(rows)
    for kind in ['copy','nodemo']:
        rows=rdz(d/(kind+'.json.gz'))
        assert [r['idx']for r in rows]==list(range(108,144))
        for r in rows:
            trial=cases[r['idx']]
            assert r['gold']==trial['target'] and control_prompt(trial,kind) in r['prompt']
        by[kind]=dict(n=len(rows),correct=sum(r['answer']==r['gold']for r in rows),
                 input_tokens=sum(r['input_tokens']for r in rows),output_tokens=sum(r['output_tokens']for r in rows))
    results=rdz(d/'online.json.gz')
    assert [r['idx']for r in results]==list(range(108))
    sizes=Counter();ok=Counter();total=0
    for r in results:
        case=cases[r['idx']]
        n=case['n'];sizes[n]+=1
        trace=[];seen=set();state=None
        for v in r['log']:
            assert not state
            assert v['prompt']==instruction(dict(n=n,turns=trace),len(trace),'raw')
            q=v['q'];assert q in '0789'and len(q)==1
            target=dict(case['turns'])
            if q=='0':
                state='complete'if set(target)==seen else 'early'
            elif q in seen or q not in target:state='invalid'
            else:
                trace.append([q,target[q]]);seen.add(q)
        assert trace==r['turns'] and state==r['status']and r['target']==case['target']
        if state=='complete':
            assert consume(case,trace)==r['pred']==r['target']
            ok[n]+=1
        else:assert r['pred'] is None
        total+=len(trace)
    by['online']=dict(episodes=len(results),outcomes=dict(Counter(r['status']for r in results)),
        complete_pairs=sum(a['status']==b['status']=='complete'for a,b in zip(results[::2],results[1::2])),
        by_size={k:[ok[k],sizes[k]]for k in sorted(sizes)},turns=total,
        input_tokens=sum(v['input_tokens']for r in results for v in r['log']),
        output_tokens=sum(v['output_tokens']for r in results for v in r['log']))
    switches=readcsv(root/'switch.csv');assert len(switches)==56
    by['switch']={k:sum(int(r[k])for r in switches)for k in list(switches[0])[2:]}
    packed=readcsv(root/'packed.csv')
    by['packed']={'rules':len(packed),'session':sum(int(v['rounds'])for v in packed),'cold':84*sum(int(v['rounds'])for v in packed)}
    save(root/'supplement.json',by)
    return by
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path,nargs='?',default=Path('runs'));print(supplemental(a.parse_args().root))
