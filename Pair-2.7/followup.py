"""Additional tests prompted by failures of the original teaching channel."""
from study import *
from teaching import *

def arrivals(tasks,lessons):
    result=[]
    for t in tasks:
        if t['turn']==1:
            participants={s:Reader(s) for s in IDS}
            definitions={}
        if not t['code']:
            continue
        key,code=t['name'],t['code']
        definitions[key]=code
        table=unpack(t['table'])
        sender=participants[t['teacher']]
        flat=sender.expand(code)
        sender.accept(key+code)
        fmt,options=welcome(key,definitions,flat,table)
        for s,peer in participants.items():
            if s==t['teacher']:
                continue
            row=dict(id=t['id'],to=s,selected=fmt,options=options)
            good=0
            for method,text in options.items():
                fresh=Reader(s)
                ack=introduce(fresh,text)
                good+=ack=='R' and fresh.memory[key].table==table
            row['valid_options']=good
            n=0
            for j,(x,y) in enumerate(t['uses'][:16]):
                v=bind(peer,key+code+'0'+x) if not j else peer.execute(key+'0'+x)
                n+=v==y
            row.update(bound_calls=n,exact=peer.memory[key].table==table)
            result.append(row)
    assert len(result)==len(lessons)
    return result

def patch_faults(tasks,faults):
    result=[]
    for r in faults:
        t=tasks[r['id']]
        sender=Reader(t['teacher'])
        student=Reader(IDS[(IDS.index(sender.seed)+1)%3])
        target=bytearray(unpack(t['table']))
        at=r['cell']
        target[at]=(target[at]+1)%4
        # Reconstruct the learner's proposal using only the literal exchanges.
        space=Space(student)
        pool=space.start()
        for triple in r['questions']:
            pool=space.observe(pool,index(triple[:2]),DIGITS.index(triple[2]))
        guess=space.guess(pool)
        proposal='P'+(guess.code if guess else '')
        assert proposal=='P'+r['proposed']
        response=offer_patch(sender,bytes(target),proposal)
        ack=take_patch(student,'D',proposal,response)
        result.append(dict(id=t['id'],kind=r['kind'],message=response,
                           correct=ack=='R' and student.memory['D'].table==target))
    return result

def pressure():
    rng=random.Random(2710)
    result=[]
    for j in range(96):
        sender=Reader(IDS[j%3])
        private=[(i,15^(1<<rng.randrange(4))) for i in range(64)]
        typ,rule=grow(Space(sender),private)
        r=dict(id=j,teacher=sender.seed,forbidden=pack([(15^m).bit_length()-1 for _,m in private]),solution=typ,transfers=0)
        if rule:
            assert useful(rule.table) and all((m>>rule.table[i])&1 for i,m in private)
            assert bytes(ref_table(rule.code).values())==rule.table
            packed='D0'+pack(rule.table)
            text=min(['D'+rule.code,packed],key=len)
            r.update(code=rule.code,table=pack(rule.table),lesson=text)
            for seed in IDS:
                if seed!=sender.seed:
                    student=Reader(seed)
                    student.accept(text)
                    r['transfers']+=student.memory['D'].table==rule.table
        result.append(r)
    return result

def follow(dest,tokenizer=None):
    tasks,lessons,faults=[read(dest/(s+'.jsonl')) for s in ('tasks','lessons','faults')]
    before=fingerprints()
    a=arrivals(tasks,lessons)
    b=patch_faults(tasks,faults)
    c=pressure()
    assert before==fingerprints()==json.loads((dest/'frozen.json').read_text())
    for key,obj in [('arrivals',a),('patches',b),('pressure',c)]:
        rows(dest/(key+'.jsonl'),obj)
    summary=dict(arrivals=len(a),options=dict(Counter(r['selected'] for r in a)),
                 all_options=sum(r['valid_options'] for r in a),bound_exact=sum(r['exact'] for r in a),
                 calls=sum(r['bound_calls'] for r in a),repairs={},pressure=dict(Counter(r['solution'] for r in c)),
                 transfers=sum(r['transfers'] for r in c))
    for kind in ('random','unasked'):
        patches=[p for p in b if p['kind']==kind]
        summary['repairs'][kind]=dict(correct=sum(p['correct'] for p in patches),
                                      types=dict(Counter(p['message'][0] for p in patches)))
    save(dest/'extra.json',summary)
    print(summary,flush=True)
    if tokenizer:
        from cost import count,turns
        cases={}
        for key in ('flat','chain','packed','selected'):
            cases['arrival_'+key]=[[w['options'][w['selected'] if key=='selected' else key],'R'] for w in a]
        cases['pressure']=[[r['lesson'],'R'] for r in c if r['transfers']]
        for kind in ('random','unasked'):
            cases['repair_'+kind]=[['D']+turns(f['questions'])+['P'+f['proposed'],p['message'],'R']
                                     for p,f in zip(b,faults) if p['kind']==kind]
        counts,_=count({s for group in cases.values() for lesson in group for s in lesson},tokenizer)
        measured={k:{label:round(mean(sum(enc[s] for s in seq) for seq in group),4)
                     for label,enc in counts.items()} for k,group in cases.items()}
        print(measured)
        save(dest/'extra_cost.json',measured)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path,nargs='?',default=HERE/'runs')
    p.add_argument('tokenizer',nargs='?',type=Path)
    a=p.parse_args()
    follow(a.dest,a.tokenizer)
