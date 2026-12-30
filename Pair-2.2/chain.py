"""Black-box sequential execution for the earlier 21-symbol readers."""
from talk import ABC,OPS,frame,parse,digits
import numpy as np
SMALL_OPS=OPS[:21]
LEFT,RIGHT=np.triu_indices(4,k=1)

def role(predict,word,text,state):
    # Identify which lanes vary on changing the unknown word in its context.
    v=frame(text,word,-1)
    x=np.tile(v,(len(SMALL_OPS),1))
    x[:,v==-1]=SMALL_OPS[:,None]
    y=predict(x,np.tile(state,(len(x),1)))
    return np.ptp(y,axis=0)>0

def explore(predict,goal,maxdepth=4,prune=True):
    """Search on demand by running the native network; never load a vocabulary mapping."""
    # One search per word. Only behavioral states and their paths exist during that search.
    states=np.arange(4,dtype='i')[None]
    paths=[()]
    seen=set()
    work=0
    # Once two inputs coincide, no deterministic suffix can separate them.
    if prune:
        diff=np.asarray(goal)[LEFT]!=np.asarray(goal)[RIGHT]
        left=LEFT[diff];right=RIGHT[diff]
    for depth in range(maxdepth):
        n=len(states)
        ids=np.tile(SMALL_OPS,n)
        x=np.repeat(ids[:,None],6,axis=1)
        s=np.zeros_like(x)
        s[:,:4]=np.repeat(states,len(SMALL_OPS),axis=0)
        result=predict(x,s)[:,:4]
        work+=len(s)
        match=np.flatnonzero((result==goal).all(1))
        if len(match):
            j=int(match[0])
            return paths[j//len(SMALL_OPS)]+(int(ids[j]),),work
        codes=result@np.array([64,16,4,1])
        if prune:
            valid=np.flatnonzero((result[:,left]!=result[:,right]).all(1))
            u,inside=np.unique(codes[valid],return_index=True)
            ind=valid[inside]
        else:
            u,ind=np.unique(codes,return_index=True)
        keep=sorted(int(j)for j,b in zip(ind,u)if b not in seen)
        if not keep:break
        seen.update(u.tolist())
        states=result[keep]
        paths=[paths[j//len(SMALL_OPS)]+(int(ids[j]),)for j in keep]
    return (),work

def learn(predict,reply,focus,example=None,prune=True):
    observed=[None]*4
    conflict=False;dialogue=[]
    if example:
        text,state,out=example
        mask=role(predict,focus,text,list(map(int,state)))
        for i in np.flatnonzero(mask):
            pos=int(state[i]);y=int(out[i])
            if observed[pos]not in (None,y):conflict=True
            observed[pos]=y
        if conflict:observed=[None]*4
    evidence=4-observed.count(None)
    while None in observed:
        missing=[i for i,x in enumerate(observed)if x is None]
        if len(missing)==3:q=str(observed.index(next(x for x in observed if x is not None)))+'6'
        else:q=digits(missing[:2])+'4'
        ans=reply(q)
        indices,_=parse(q)
        if len(ans)!=len(indices)or set(ans)-set('0123'):raise ValueError('Invalid reply')
        for i,v in zip(indices,ans):observed[i]=int(v)
        dialogue.append((q,ans))
    path,work=explore(predict,observed,prune=prune)
    return path,dialogue,work,evidence

def execute(predict,focus,text,states,path):
    if not path:raise ValueError('No composition')
    states=np.asarray(states,dtype='i').reshape(-1,6)
    original=states.copy()
    # Estimate roles separately for every state, using only counterfactual predictions.
    v=frame(text,focus,-1)
    n=len(states);slots=len(SMALL_OPS)
    x=np.tile(v,(n*slots,1));x[:,v==-1]=np.tile(SMALL_OPS,n)[:,None]
    alt=predict(x,np.repeat(states,slots,axis=0)).reshape(n,slots,6)
    mask=np.ptp(alt,axis=1)>0
    for op in path[:-1]:
        states=predict(np.full_like(original,op),states)
    last=np.tile(frame(text,focus,path[-1]),(n,1))
    return predict(last,np.where(mask,states,original))
