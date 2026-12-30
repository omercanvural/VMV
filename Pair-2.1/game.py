"""Teaching schedules, six-bit feedback and a promotion gate."""
from language import Policy,structure,words,width,context,draw,full,Receiver,np
from task import skeleton,BASE,save,read
from transmit import invert
from time import process_time as cpu
from pathlib import Path
from functools import lru_cache

N=54
CHECK=8
SIZES=(21,256)
SEEDS=tuple(range(1800,1808))
SETTINGS={256:(.22,.7,.02),21:(.32,1.,.035)}

@lru_cache(maxsize=2)
def world(size):
    return skeleton(size)
def speak(p,groups):
    return np.vstack([p.emit(g)for g in groups])
def symbols(p):
    return sum(len(j)+bool(t)for j,t in p.forms.values())/9
def texts(x):
    return [''.join(full.units[t]for t in row if t)for row in x]
def support(size):
    return {tuple(full.tables[i].tolist()):int(i)for i in words(size)}
def certify(result,size,patterns):
    # As a future sender the learner receives six intended functions. The public
    # inventory binds those input functions to dataset IDs only after inversion.
    if result is None:return None
    dictionary,rules=result
    known=support(size)
    if set(dictionary)!=set(known) or set(rules)!=patterns:return None
    if len(set((len(o),t)for o,t in rules.values()))!=9:return None
    p=Policy(size)
    for meaning,token in dictionary.items():p.lex[known[meaning]]=token
    p.forms=rules
    return p

def lesson(data,seed,steps,split='dev',cover=False,warmup=16):
    rng=np.random.default_rng(2000000+seed)
    v=data[split]
    start,y=context(np.vstack(v),rng)
    feed=[]
    freq=np.zeros((full.V,4),dtype=np.int32)
    for step in range(steps):
        if not cover or step<warmup:
            g=draw(data['train'],rng,6)
            states,goal=context(np.vstack(g),rng)
        else:
            # Keep the pattern balance. Prefer rows with underexposed operations.
            # Choose a starting state with low prior exposure for each operation.
            pool=np.stack(draw(data['train'],rng,64))
            total=freq.sum(1).astype('d')
            score=(1/np.sqrt(1+total[pool])).sum(2)+rng.uniform(0,.018,(9,64))
            idx=np.argpartition(score,-6,axis=1)[:,-6:]
            g=pool[np.arange(9)[:,None],idx]
            rows=g.reshape(-1,6)
            states=np.argmin(freq[rows]+rng.random((*rows.shape,4)),axis=2).astype('i')
            goal=full.tables[rows,states].astype('i')
        if cover:np.add.at(freq,(np.vstack(g),states),1)
        order=rng.permutation(N)
        feed.append((g,order,states[order],goal[order]))
    return feed,(v,start,y)

def run(p,seed,session,mode='judge',refresh=False,callback=None,tuning=None,parts=1):
    """Judge and visitor runs have a fixed budget. Promotion may stop early."""
    agent=Receiver(4000000+seed,width(p.size))
    feed,(groups,start,target)=session
    vx=speak(p,groups)
    curve=[]
    streak=0;hit=None
    timer=[0.,0.]
    seen=[]
    if mode=='promote':
        expect={structure(row[0].tolist())[0]for row in groups}
    new=None
    for j,(g,order,state,y)in enumerate(feed,1):
        t=cpu()
        msg=speak(p,g)[order]
        timer[0]+=cpu()-t
        if mode=='promote':seen.append(msg)
        t=cpu()
        if refresh and j in (81,161):
            for param in agent.net.values():param*=.18
            agent.opt=type(agent.opt)(agent.net)
        for first in range(0,N,N//parts):
            ix=slice(first,first+N//parts)
            guess=agent.guess(msg[ix],state[ix],True)
            if tuning is None:
                agent.reward(guess==y[ix])
            else:
                from player import gradients
                rate,mult,decay=tuning
                x,s,cache,act=agent.last
                prior=agent.net['gate'].copy()
                agent.opt.update(gradients(agent.net,x,s,cache,act,act==y[ix]),rate)
                agent.net['gate'][:]=(prior+mult*(agent.net['gate']-prior))*(1-decay)
        timer[1]+=cpu()-t
        if j%CHECK==0:
            acc=int((agent.predict(vx,start)==target).all(1).sum())
            curve.append([j*N,acc,*timer])
            if callback is not None and j in (80,240):callback(j,agent.net)
            streak=streak+1 if acc>=len(target)*.95 else 0
            if streak>=3:
                if hit is None:hit=j*N
                if mode=='promote' and acc==len(target):
                    new=certify(invert(agent.net,np.vstack(seen)),p.size,expect)
                    if new is not None:break
    return dict(hit=hit,curve=curve),agent,new

def accuracy(net,policy,groups,s,y):
    x=speak(policy,groups)
    from player import observe
    return int((observe(net,x,s)[0].argmax(2)==y).all(1).sum())

def changes(a,b):
    return dict(words=int(np.count_nonzero(a.lex!=b.lex)),
                orders=sum(a.forms[k][0]!=b.forms[k][0]for k in a.forms),
                endings=sum(a.forms[k][1]!=b.forms[k][1]for k in a.forms))
