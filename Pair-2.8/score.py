"""Score literal messages at both ends of each handoff. No generated code is executed."""
from pilot import *
from contest import TOKENS
from encoding import count
import argparse,hashlib
from pathlib import Path

def evaluate(data,fmt,lesson,reply):
    examples=lesson.splitlines()
    answers=reply.splitlines()
    results=[]
    for i,r in enumerate(data):
        msg=examples[i] if i<len(examples) else ''
        out=answers[i] if i<len(answers) else ''
        try:
            rule=parse(fmt,msg)
            decoded=content(rule)
            predicted=''.join(decide(rule,q) for q in r['queries'].split())
        except (ValueError,TypeError,IndexError):
            decoded=predicted=''
        valid=bool(re.fullmatch('[0-3]{8}',out))
        results.append(dict(case=i+1,sent=msg,teacher_valid=bool(decoded),teacher_ok=decoded==r['table'],
                            implied=predicted,received=out,want=r['gold'],faithful=valid and predicted==out,
                            digits=sum(a==b for a,b in zip(out,r['gold'])) if valid else 0,exact=out==r['gold']))
    return results

def records():
    groups=tasks()
    observed=[]
    for n,data in groups.items():
        for f in FORMATS:
            for sender in MODELS:
                k=f'{n}-{f}-{sender}'
                msg,reply=[read(HOME/'replies'/(k+'-'+role+'.txt')) for role in ('teach','learn')]
                tp,lp=teacher(f,data),learner(f,data,msg)
                assert read(HOME/'prompts'/f'{n}-{f}-teach.txt')==tp
                assert read(HOME/'prompts'/(k+'-learn.txt'))==lp
                observed.append((k,n,f,sender,evaluate(data,f,msg,reply),[tp,msg,lp,reply]))
    return observed

def totals(runs,development):
    rr=[v for s in runs for v in s['rows']]
    correct=sum(v['exact'] for v in rr)
    out=dict(handoffs=len(rr),exact=correct,
             **{k:sum(v[k] for v in rr) for k in ('teacher_ok','teacher_valid','faithful','digits')})
    for label in TOKENS:
        parts=[sum(s[label][i] for s in runs) for i in range(4)]
        setup=development.get(label,0)
        live=sum(parts)
        out[label]=dict(parts=parts,traffic=live,setup=setup,full=live+setup,
                        live_per_exact=round(live/correct,4) if correct else None,
                        full_per_exact=round((live+setup)/correct,4) if correct else None)
    return out

def compare(runs):
    a,b=([r['exact'] for s in runs if s['format']==fmt for r in s['rows']] for fmt in FORMATS)
    return dict(both=sum(x and y for x,y in zip(a,b)),pair_only=sum(x and not y for x,y in zip(a,b)),
                json_only=sum(y and not x for x,y in zip(a,b)),neither=sum(not x and not y for x,y in zip(a,b)))

def finish(runs):
    dev=select()['development']
    summary={f:totals([r for r in runs if r['format']==f],dev if f=='pair' else {}) for f in FORMATS}
    summary['paired']=compare(runs)
    p,j=summary['pair'],summary['json']
    summary['replace']=p['exact']>=j['exact'] and all(p[k]['full']*j['exact']<j[k]['full']*p['exact'] for k in TOKENS)
    summary['first_cheaper_mix']={}
    for k in TOKENS:
        margin=j[k]['traffic']*p['exact']-p[k]['traffic']*j['exact']
        summary['first_cheaper_mix'][k]=1+dev[k]*j['exact']//margin if margin>0 else None
    bysize={}
    for size in SIZES:
        group=[s for s in runs if s['size']==size]
        bysize[str(size)]={f:totals([s for s in group if s['format']==f],{}) for f in FORMATS}
        bysize[str(size)]['paired']=compare(group)
    return dict(summary=summary,batches=bysize,sessions=runs)

def score(tokenizer=None,record=False):
    if record and not tokenizer:
        raise ValueError('Recording the counts requires a tokenizer')
    data=records()
    if tokenizer:
        enc,meta=count([t for *_,seq in data for t in seq],tokenizer)
        counts=dict(tokenizers=meta,sessions={k:{label:[table[t] for t in seq] for label,table in enc.items()}
                         for k,*_,seq in data})
        if record:
            store(HOME/'tokens.json',counts)
        assert counts==json.loads((HOME/'tokens.json').read_text())
    counts=json.loads((HOME/'tokens.json').read_text())
    runs=[]
    for k,n,f,a,rr,seq in data:
        runs.append(dict(key=k,size=n,format=f,teacher=MODELS[a],learner=MODELS['s' if a=='a' else 'a'],
                         texts_sha256=[hashlib.sha256(t.encode()).hexdigest() for t in seq],
                         **counts['sessions'][k],rows=rr))
    out=finish(runs)
    if record:
        store(HOME/'scores.json',out)
    assert out==json.loads((HOME/'scores.json').read_text())
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tokenizer',type=Path)
    p.add_argument('--record',action='store_true')
    args=p.parse_args()
    result=score(**vars(args))
    print(json.dumps(result['summary'],indent=2))
    for row in result['sessions']:
        print(row['key'],sum(r['exact'] for r in row['rows']),row['o200k'],row['qwen'])
        for v in row['rows']:
            if not v['exact'] or not v['teacher_ok']:
                print(v)
