"""Interleaved invention, teaching and held-out tests. Run with assertions enabled."""
from peers import *
from oracle import ref_table, literal, random_frames
import random
import time
import json
import hashlib
import argparse
import platform
import csv
from collections import Counter
from statistics import mean

def dumps(obj):
    return json.dumps(obj,separators=(',',':'))

def save(path,obj):
    path.write_text(json.dumps(obj,indent=2)+'\n')

def rows(path,data):
    path.write_text(''.join(dumps(r)+'\n' for r in data))

def read(path):
    return [json.loads(s) for s in path.read_text().splitlines()]

def fingerprints():
    return {str(s):hashlib.sha256((V26/'runs'/f'{s}.json').read_bytes()).hexdigest() for s in IDS}

def sensors():
    rng = random.Random(2701)
    for idx in rng.sample(range(24**3),96):
        enc = [PERMS[(idx//d)%24] for d in (576,24,1)]
        shown,held = {},{}
        for color in range(4):
            clean = [p[color] for p in enc]
            def put(row, dest):
                dest[16*row[0]+4*row[1]+row[2]]=color
            put(clean,shown)
            for j in range(3):
                noise = [q for q in range(4) if q != clean[j]]
                rng.shuffle(noise)
                for h,bad in enumerate(noise):
                    row = clean.copy()
                    row[j] = bad
                    put(row,held if h==2 else shown)
        assert len(shown)==28 and len(held)==12 and not shown.keys() & held.keys()
        # The first four examples for the baseline are the four clean observations.
        clean = [(16*enc[0][v]+4*enc[1][v]+enc[2][v],v) for v in range(4)]
        yield [(i,1<<v) for i,v in sorted(shown.items())], held, clean, enc

def free_tasks():
    rng = random.Random(2702)
    for group in range(12):
        for gen in range(8):
            yield group,gen,[(i,15^(1<<rng.randrange(4))) for i in rng.sample(range(64),24)]

def compare(t,held):
    return sum(t[i]==v for i,v in held.items()) if t else 0

def stream_cases(flat,rng):
    reference = ref_table(flat)
    bank = []
    for j in range(17):
        n = 6 if j<16 else 257
        init = rng.choice(ROOTS[1:])
        frames = random_frames(rng,n)
        y,_ = literal(reference,init,frames)
        bank.append((init+frames,y))
    return bank,bytes(reference.values())

def answer(table):
    return lambda q:respond(table,q)

def validate(learner, proposal, sender, original, name):
    # The sender checks a literal spelling against its own complete rule.
    if proposal is not None and sender.interpret(proposal.code).table==original:
        return 'R'
    return name+'0'+pack(original)

def trial(identifier, track, group, generation, constraints, team, students, teacher_ix,
          rng, compute, log, previous='', extra=None):
    name = NAMES[generation]
    sender = team[teacher_ix]
    old = [r.table for r in sender.memory.values()]
    t0 = time.process_time_ns()
    space = Space(sender,previous)
    chosen,tried = space.invent(constraints,old,track=='free')
    compute.append((identifier,sender.seed,'invent',time.process_time_ns()-t0))
    row = dict(id=identifier,track=track,group=group,turn=generation+1,teacher=sender.seed,
               name=name,previous=previous,private=constraints,scored=tried,code=None)
    if extra:
        held,clean,perm = extra
        baseline,_ = space.invent([(i,1<<v) for i,v in clean])
        row.update(held=sorted(held.items()),clean=clean,enc=perm,
                   one_sensor=compare(bytes(perm[0].index(i//16) for i in range(64)),held),
                   four_correct=compare(baseline.table,held),four_code=baseline.code,
                   held_correct=compare(chosen.table if chosen else None,held))
    if chosen is None:
        return row
    code,table = chosen.code,chosen.table
    assert all(allowed >> table[i]&1 for i,allowed in constraints)
    if track=='free':
        assert table not in old and useful(table)
    flat = sender.expand(code)
    bank,reference = stream_cases(flat,rng)
    assert reference == table
    row.update(code=code,table=pack(table),uses=bank,expanded_chars=len(flat),
               reuses=bool(previous and previous in code))
    if extra:
        # Three valid majority completions illustrate the scope of ambiguous labels.
        def decode(i):
            return [p.index(i//d%4) for d,p in zip((16,4,1),perm)]
        undecided = [i for i in range(64) if len(set(decode(i)))==3]
        row['unlabelled']=len(undecided)
        row['choices']=[sum(table[i]==decode(i)[j] for i in undecided) for j in range(3)]
    assert sender.accept(name+code)=='R'
    students[teacher_ix].accept(name+code)
    for ix,receiver in enumerate(team):
        if ix==teacher_ix:
            continue
        pupil = students[ix]
        t0=time.process_time_ns()
        ack=receiver.accept(name+code)
        compute.append((identifier,receiver.seed,'define',time.process_time_ns()-t0))
        direct=receiver.memory[name].table
        assert ack=='R'
        # New arrivals have the VMV 2.6 operations but none of this episode's aliases.
        fresh=Reader(receiver.seed)
        try:
            fresh.accept(name+code)
            cold=fresh.memory[name].table==table
        except ValueError:
            cold=False
        new=Reader(receiver.seed)
        new.accept(name+flat)
        assert new.memory[name].table==table
        t0=time.process_time_ns()
        local=Space(pupil,previous)
        predicted,dialogue,early=probe(local,answer(table))
        compute.append((identifier,pupil.seed,'active',time.process_time_ns()-t0))
        # Freeze the prediction before evaluation. The learner receives no examples or labels.
        assert predicted is not None
        pupil.accept(name+predicted.code)
        guessed=pupil.memory[name].table
        t0=time.process_time_ns()
        control,ordered,_=probe(local,answer(table),fixed=True)
        compute.append((identifier,pupil.seed,'ordered',time.process_time_ns()-t0))
        unseen=set(range(64))-{index(d[:2]) for d in dialogue}
        audit=validate(pupil,predicted,sender,table,name)
        direct_trials=active_trials=0
        for x,y in bank:
            direct_trials+=receiver.execute(name+'0'+x)==y
            active_trials+=pupil.execute(name+'0'+x)==y
        log.append(dict(id=identifier,to=pupil.seed,direct=direct==table,active=guessed==table,
             early=bool(early and early.table==table),fixed=bool(control and control.table==table),
             direct_calls=direct_trials,active_calls=active_trials,cold=cold,
             proposed=predicted.code,queries=dialogue,ordered=ordered,
             unseen=len(unseen),unseen_correct=sum(guessed[i]==table[i] for i in unseen),checked=audit))
    return row

def negative(tasks,log):
    rng=random.Random(2703)
    by_id={r['id']:r for r in log}
    faults=[]
    for r in tasks:
        if not r['code'] or r['track']!='sensor':
            continue
        target=unpack(r['table'])
        sender=Reader(r['teacher'])
        learner=Reader(by_id[r['id']]['to'])
        ordinary=by_id[r['id']]['queries']
        skipped=sorted(set(range(64))-{index(x[:2]) for x in ordinary})
        for test,at in [('random',rng.randrange(64)),('unasked',rng.choice(skipped))]:
            actual=bytearray(target)
            actual[at]=(actual[at]+1)%4
            actual=bytes(actual)
            space=Space(learner)
            guess,questions,_=probe(space,answer(actual))
            audit=validate(learner,guess,sender,actual,'D')
            fresh=Reader(learner.seed)
            fresh.accept('D'+guess.code if audit=='R' else audit)
            faults.append(dict(id=r['id'],kind=test,cell=at,raw=bool(guess and guess.table==actual),
                rejected=guess is None,changed=questions!=ordinary,repair=fresh.memory['D'].table==actual,
                proposed=guess.code if guess else '',questions=questions,check=audit))
    return faults

def summarize(tasks,log,faults):
    sensors=[r for r in tasks if r['track']=='sensor']
    free=[r for r in tasks if r['track']=='free' and r['code']]
    out=dict(tasks=len(tasks),solved=sum(bool(t['code']) for t in tasks),
             sensor=dict(n=len(sensors),solved=sum(bool(t['code']) for t in sensors),
                         perfect=sum(t['held_correct']==12 for t in sensors),
                         total=len(sensors)*12,
                         **{k:sum(t[k] for t in sensors) for k in ('held_correct','one_sensor','four_correct')}),
             free=dict(n=len(tasks)-len(sensors),solved=len(free),
                       unique=len({t['table'] for t in free}),reused=sum(t['reuses'] for t in free),
                       eligible=sum(bool(t['previous']) for t in free)),
             unique=len({t['table'] for t in tasks if t['code']}),teaching={},faults={})
    for group in ('sensor','free','both'):
        ids={r['id'] for r in tasks if group in (r['track'],'both')}
        ls=[s for s in log if s['id'] in ids]
        item=dict(sessions=len(ls),intended=len(ids)*2,
                  **{k:sum(t[k] for t in ls) for k in ('direct','active','early','fixed','cold','unseen',
                                                      'unseen_correct','direct_calls','active_calls')})
        for key in ('queries','ordered'):
            counts=Counter(len(r[key]) for r in ls)
            item[key]=dict(mean=round(mean(len(r[key]) for r in ls),4),hist=dict(sorted(counts.items())))
        out['teaching'][group]=item
    for kind in ('random','unasked'):
        cases=[s for s in faults if s['kind']==kind]
        out['faults'][kind]=dict(n=len(cases),**{k:sum(s[k] for s in cases) for k in ('raw','rejected','changed','repair')})
    return out

def run(dest):
    dest.mkdir(exist_ok=True,parents=True)
    before=fingerprints()
    tasks,log,compute=[],[],[]
    rng=random.Random(2704)
    def readers():
        return [Reader(s) for s in IDS]
    for i,(examples,held,clean,perm) in enumerate(sensors()):
        tasks.append(trial(i,'sensor',i,0,examples,readers(),readers(),i%3,rng,compute,log,
                           extra=(held,clean,perm)))
        if i%24==23:
            print('Sensor',i+1,flush=True)
    for g,k,constraints in free_tasks():
        if k==0:
            team,students,previous=readers(),readers(),''
        r=trial(len(tasks),'free',g,k,constraints,team,students,(g+k)%3,rng,compute,log,previous)
        if r['code']:
            previous=r['name']
        tasks.append(r)
        if k==7:
            print('Invention',g+1,flush=True)
    faults=negative(tasks,log)
    assert before==fingerprints()
    summary=summarize(tasks,log,faults)
    rows(dest/'tasks.jsonl',tasks)
    rows(dest/'lessons.jsonl',log)
    rows(dest/'faults.jsonl',faults)
    save(dest/'summary.json',summary)
    save(dest/'frozen.json',before)
    save(dest/'host.json',dict(python=platform.python_version(),arch=platform.machine(),os=platform.system()))
    with (dest/'cpu.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('task','seed','operation','process_ns'))
        w.writerows(compute)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path,nargs='?',default=HERE/'runs')
    run(**vars(p.parse_args()))
