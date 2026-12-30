"""VMV 2.1 cultural transmission and candidate selection."""
from game import *
from player import observe
from concurrent.futures import ProcessPoolExecutor
import argparse,json,subprocess,copy,csv
BRANCHES=('free','guard')
KEYS=((1,2,3,0),(1,0,2,3),(0,1,2,2))
CORE=tuple(support(256)[k] for k in KEYS)
IDS=words(256).tolist()
REST=[j for j in IDS if j not in CORE]
def load(path):
    with np.load(path,allow_pickle=False)as z:return dict(z)
def policy(path):return Policy.restore(read(path))
def datafile(k,name):return BASE/'past'/str(k)/name
def founder(k):return policy(datafile(k,'start.json'))
def write(path,rows):
    with path.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def rows(path):
    with path.open()as f:return list(csv.DictReader(f))
def arguments():
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path,nargs='?',default=Path('runs'))
    p.add_argument('--workers',type=int,default=6)
    return p.parse_args()
class Meter:
    def __init__(self):
        self.node=subprocess.Popen(['node',str(BASE/'tokens.mjs')],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def count(self,groups):
        self.node.stdin.write(json.dumps(groups)+'\n');self.node.stdin.flush()
        return json.loads(self.node.stdout.readline())
    def close(self):
        self.node.stdin.close();assert self.node.wait()==0

def propose(p,data,rng):
    yield 'inherit',p
    freq=np.bincount(np.vstack(data['train']).ravel(),minlength=full.V)
    rare=sorted(REST,key=lambda i:freq[i])[:140]
    hot=sorted(REST,key=lambda i:-freq[i])[:21]
    for i in range(24):
        c=copy.deepcopy(p)
        if i<8:
            kind='rare'
            pairs=rng.choice(rare,(i%3+1,2),replace=False)
        elif i<16:
            kind='lexicon'
            pairs=rng.choice(REST,(4+4*(i%4),2),replace=False)
        else:
            kind='frequency'
            a=[j for j in hot if p.lex[j]>=33]
            b=[j for j in REST if p.lex[j]<25 and j not in hot]
            pairs=list(zip(rng.permutation(a),rng.permutation(b)))+list(rng.choice(hot,(1+i%3,2),replace=False))
        for x,y in pairs:c.lex[x],c.lex[y]=c.lex[y],c.lex[x]
        if i>=8 and i%4!=0:
            kind+='+syntax'
            for _ in range(1+i%3):
                key=rng.choice(sorted(c.forms))
                pos=c.forms[key][0]
                a,b=rng.choice(len(pos),2,replace=False)
                pos[a],pos[b]=pos[b],pos[a]
            if i%2:
                n=rng.choice([2,3,4])
                a,b=rng.choice(sorted(k for k,r in c.forms.items()if len(r[0])==n),2,replace=False)
                c.forms[a][1],c.forms[b][1]=c.forms[b][1],c.forms[a][1]
        assert all(c.lex[j]==p.lex[j]for j in CORE)
        assert len(set(c.lex[IDS]))==256
        yield kind,c

def choose(p,teachers,data,rng,sid,meter,branch):
    pool=data['dev']
    s,y=context(np.vstack(pool),rng)
    proposed=list(propose(p,data,rng))
    xs=[speak(c,pool)for _,c in proposed]
    costs=meter.count([texts(x)for x in xs])
    stats=[]
    for i,((name,c),x,cost)in enumerate(zip(proposed,xs,costs)):
        dev=[int((observe(net,x,s)[0].argmax(2)==y).all(1).sum())for net in teachers] if branch=='guard' else []
        ok=not dev or min(dev)>=.96*len(y)
        stats.append(dict(name=name,dev=dev,eligible=ok,tokens=cost/len(y),delta=changes(p,c)))
    valid=sorted([i for i in range(1,len(stats))if stats[i]['eligible']],key=lambda i:stats[i]['tokens'])
    trial=[0]+valid[:3]
    if valid:
        alt=max(valid,key=lambda i:sum(stats[i]['delta'].values()))
        if alt not in trial:trial.append(alt)
    for i in trial:stats[i]['probes']=[]
    for j in range(3):
        trialseed=sid+1000000+j
        feed=lesson(data,trialseed,112,cover=True)
        for i in trial:
            h=run(proposed[i][1],trialseed,feed,refresh=True,tuning=SETTINGS[256])[0]
            stats[i]['probes'].append(h['hit']or 6480)
    for i in trial:
        u=stats[i];t=u['probes']
        u['loss']=float(.60*u['tokens']/5+(.25*np.mean(t)+.15*max(t))/6480)
    winner=min(trial,key=lambda i:(not stats[i]['eligible'],stats[i]['loss']))
    return proposed[winner][1],dict(choice=winner,candidates=stats)

def grow(job):
    root,k,branch=job
    d=root/str(k)/branch;d.mkdir(parents=True,exist_ok=False)
    data=world(256);p=founder(k);save(d/'0.json',p.export())
    teachers=[load(datafile(k,'V2.npz'))] if branch=='guard'else []
    meter=Meter()
    try:
        for j in range(6):
            key=21000000+1000*(k-1800)+j*10
            for attempt in range(5):
                h,agent,inherited=run(p,key+attempt,lesson(data,key+attempt,400,cover=True),'promote',True)
                if inherited and inherited.export()==p.export():break
            else:raise RuntimeError((k,j,'promotion failed'))
            np.savez_compressed(d/f'{j}.npz',**agent.net)
            if branch=='guard':teachers.append(agent.net)
            c,trace=choose(inherited,teachers,data,np.random.default_rng(key),key,meter,branch)
            save(d/f'{j+1}.json',c.export())
            save(d/f'trace{j+1}.json',dict(seed=key+attempt,training=h,**trace))
            p=c
        print(k,branch,changes(founder(k),p),flush=True)
    finally:meter.close()
if __name__=='__main__':
    opt=arguments()
    with ProcessPoolExecutor(opt.workers)as pool:list(pool.map(grow,[(opt.root,k,b)for k in SEEDS for b in BRANCHES]))
