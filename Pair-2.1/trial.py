"""Paired native readers, plus a separate three-primitive curriculum."""
from evolve import *
from core import Core
import random
PANEL=756*16
def tasks(seed):
    tests=world(256)['test']
    p=np.vstack(tests)
    s,y=context(np.tile(p,(16,1)),np.random.default_rng(seed))
    return tests,s,y,full.tables[p]
def table(net,x):
    return np.stack([observe(net,x,np.full((len(x),6),i,dtype='i'))[0].argmax(2)for i in range(4)],axis=2)
def evaluate(t,s,y,truth):
    pred=t[np.arange(len(y))[:,None]%len(t),np.arange(6)[None,:],s]
    return int((pred==y).all(1).sum()),int((t==truth).all((1,2)).sum())
def natives(root,k):
    p=founder(k)
    explicit=Policy(256);explicit.forms={key:[list(range(6)),0]for key in p.forms}
    return dict(V2=p,**{b:policy(root/str(k)/b/'6.json')for b in BRANCHES},explicit=explicit)
def teach_core(seed):
    """Use the VMV receiver with 3 vocabulary slots. Every round covers all 12 pairs 3 times."""
    rng=np.random.default_rng(31000000+seed)
    a=Receiver(32000000+seed,7)
    selected=[4,5,6]
    truth=np.array(KEYS,dtype='i')
    streak=0;hit=None;curve=[];timer=0
    for j in range(1,81):
        order=rng.permutation(np.tile(np.arange(12),3)).reshape(6,6)
        s=order%4
        x=order//4+4
        y=truth[x-4,s]
        t=cpu()
        guess=a.guess(x,s,True)
        a.reward(guess==y)
        timer+=cpu()-t
        right=int((a.net['action'][selected].argmax(2)==truth).sum())
        curve.append([j*6,right])
        streak=streak+1 if right==12 else 0
        if streak==3:
            hit=j*6
            break
    return a,hit,curve,timer
def learn(job):
    root,k,i=job;d=root/str(k)
    seed=24100000+100*(k-1800)+i
    groups,s,y,truth=tasks(seed+1000000)
    policies=natives(root,k)
    feed=lesson(world(256),seed,240,'val',cover=True)
    names=list(policies);random.Random(seed).shuffle(names)
    runs=[];logs={}
    for name in names:
        p=policies[name]
        h,agent,_=run(p,seed,feed,'visitor',True,tuning=SETTINGS[256])
        logs[name]=h
        hits,exact=evaluate(table(agent.net,speak(p,groups)),s,y,truth)
        cap=h['hit']or 12960
        at=h['curve'][cap//432-1]
        runs.append(dict(line=k,rep=i,seed=seed,format=name,hit=h['hit'],capped=cap,early=int(cap<=4320),
                         correct=hits,cases=PANEL,complete=exact,cpu=at[2]+at[3]))
        if i==0:np.savez_compressed(d/f'{name}-new.npz',**agent.net)
    core,hit,curve,time=teach_core(seed)
    np.savez_compressed(d/f'core{i}.npz',**core.net)
    save(d/f'train{i}.json',dict(seed=seed,native=logs,core=curve))
    return runs,dict(line=k,rep=i,seed=seed,hit=hit,capped=hit or 480,atom_cells=curve[-1][1],cpu=time)
def stats(rows,key):
    a=np.array([r['capped']for r in rows])
    print(key,len(rows),sum(bool(r['hit'])for r in rows),sum(r.get('early',0)for r in rows),np.percentile(a,[50,90,100],method='inverted_cdf'),
        sum(r.get('correct',0)for r in rows),round(1000*np.median([r['cpu']for r in rows]),4))
if __name__=='__main__':
    a=arguments()
    jobs=[(a.root,k,i)for k in SEEDS for i in range(8)]
    with ProcessPoolExecutor(a.workers)as pool:result=list(pool.map(learn,jobs))
    normal=[r for group,_ in result for r in group]
    core=[row for _,row in result]
    write(a.root/'learners.csv',normal);write(a.root/'core.csv',core)
    for k in ('V2','free','guard','explicit'):stats([r for r in normal if r['format']==k],k)
    stats(core,'core')
