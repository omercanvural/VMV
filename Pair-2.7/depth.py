"""A bounded search for nested VMV rules on dense private constraints."""
from study import *

def search(space, forbidden):
    failures=[flag(x==y for x,y in zip(a.table,forbidden)) for a in space.arms]
    def rank(mask,code):
        errors=min((f & mask).bit_count() for f in failures)
        return errors,len(code),mask.bit_count(),code
    def first_ok(mask):
        return next((a.code for a,f in zip(space.arms,failures) if not f & mask),None)
    beam={FULL:''}
    for depth in range(1,6):
        next_level={}
        for mask,prior in beam.items():
            for test,group in space.tests:
                cells=mask&group
                if not cells or cells==mask:
                    continue
                arm=first_ok(cells)
                if not arm:
                    continue
                rest=mask^cells
                code=prior+test+arm
                if rest not in next_level or (len(code),code)<(len(next_level[rest]),next_level[rest]):
                    next_level[rest]=code
        ranked=sorted((rank(m,p),m,p) for m,p in next_level.items())[:48]
        valid=[]
        for score,rest,prefix in ranked:
            if score[0]:
                break
            for arm,f in zip(space.arms,failures):
                if f&rest:
                    continue
                code=prefix+arm.code+'C'*depth
                table=space.reader.interpret(code).table
                if useful(table) and all(x!=y for x,y in zip(table,forbidden)):
                    valid.append(Rule(code,table))
        if valid:
            return min(valid,key=lambda r:(len(r.code),r.code))
        beam={m:p for score,m,p in ranked}
    return None

def run_depth(dest,tokenizer=None):
    out=[]
    original=read(dest/'pressure.jsonl')
    t0=time.process_time()
    for seed in (2710,2711):
        rng=random.Random(seed)
        for j in range(96):
            sender=Reader(IDS[j%3])
            forbidden=bytes(rng.randrange(4) for _ in range(64))
            if seed==2710:
                assert original[j]['forbidden']==pack(forbidden)
            rule=search(Space(sender),forbidden)
            r=dict(seed=seed,id=j,teacher=sender.seed,forbidden=pack(forbidden),depth=None,transfers=0)
            if rule:
                assert bytes(ref_table(rule.code).values())==rule.table
                text=min(('D'+rule.code,'D0'+pack(rule.table)),key=len)
                r.update(code=rule.code,table=pack(rule.table),lesson=text,depth=rule.code.count('C'))
                for s in IDS:
                    if s!=sender.seed:
                        peer=Reader(s)
                        peer.accept(text)
                        r['transfers']+=peer.memory['D'].table==rule.table
            out.append(r)
        print(seed,Counter(r['depth'] for r in out if r['seed']==seed),flush=True)
    assert fingerprints()==json.loads((dest/'frozen.json').read_text())
    print('CPU seconds for both sets',time.process_time()-t0,flush=True)
    rows(dest/'depth.jsonl',out)
    if tokenizer:
        from cost import count
        unique={'R'} | {r['lesson'] for r in out if r['depth']}
        counts,_=count(unique,tokenizer)
    summary={}
    for seed in (2710,2711):
        group=[r for r in out if r['seed']==seed]
        solved=[r for r in group if r['depth']]
        stats=dict(n=len(group),solved=len(solved),transfers=sum(r['transfers'] for r in group),
                   histogram=dict(Counter(r['depth'] for r in solved)),packed=sum(r['lesson'][1]=='0' for r in solved))
        if tokenizer:
            stats['tokens']={name:round(mean(enc[r['lesson']]+enc['R'] for r in solved),4) for name,enc in counts.items()}
        summary[seed]=stats
    if tokenizer:
        save(dest/'depth.json',summary)
    print(summary)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path,nargs='?',default=HERE/'runs')
    p.add_argument('tokenizer',nargs='?',type=Path)
    a=p.parse_args()
    run_depth(a.dest,a.tokenizer)
