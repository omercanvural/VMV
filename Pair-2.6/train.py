"""Recover local predictions from frozen 2.5 readers and fit a small equality gate."""
from pathlib import Path
import sys, json, time, hashlib, itertools, argparse, platform
import torch
from torch import nn
import torch.nn.functional as F
HERE=Path(__file__).resolve().parent
V25=HERE.parent/'Pair-2.5'
sys.path.insert(0,str(V25))
import encoding25 as old
torch.set_num_threads(1)
def save(file,obj):
    file.write_text(json.dumps(obj,indent=2)+'\n')
def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()
class Compare(nn.Module):
    def __init__(self):
        super().__init__()
        self.letters=nn.Embedding(4,8)
        self.scores=nn.Linear(8,2)
    def forward(self,x):
        return self.scores((self.letters(x[:,0])-self.letters(x[:,1])).square())
class Flat(nn.Module):
    def __init__(self):
        super().__init__()
        self.model=nn.Sequential(nn.Linear(16,48),nn.GELU(),nn.Linear(48,48),nn.GELU(),nn.Linear(48,4))
    def forward(self,x):
        return self.model(F.one_hot(x,4).float().flatten(1))
def dataset():
    x=torch.tensor(list(itertools.product(range(4),repeat=4)))
    l,r,t,f=x.T
    y=torch.where(l==r,t,f)
    unseen=r==(l+1)%4
    test=unseen|((l+2*r+t+f)%4==0)
    return x,y,test,unseen
@torch.no_grad()
def derive(seed):
    p=V25/'runs'/str(seed)/'base.pt'
    reader=old.load(V25/'runs',seed)
    ids=torch.tensor(list(itertools.product(range(1,17),repeat=2)))
    source=torch.arange(4).expand(256,4)
    unary=reader.execute('word',source,ids)
    # Two legal grammar probes, ab and eb. Only position zero is observed.
    # Both have a second operand in slot six. The other slots are fixed.
    indices=torch.tensor(list(itertools.product(range(4),repeat=2)))
    x=torch.full((16,6,6),4,dtype=torch.long)
    x[:,:2]=indices[:,:,None]
    choices=[]
    for label in ['ab','eb']:
        mask=next(i for i in range(1,63)if old.spell(i)==label)
        choices.append(reader.execute('grammar',x,torch.tensor([mask,0,0]).expand(16,3))[:,0])
    pair=torch.stack(choices,1)
    return unary,pair,digest(p)
def predict(model,kind,x,pair):
    action=model(x).argmax(1)
    return pair[x[:,2]*4+x[:,3],action] if kind=='gate'else action
def fit(seed,kind,pair):
    torch.manual_seed(seed)
    model=Compare() if kind=='gate' else Flat()
    opt=torch.optim.AdamW(model.parameters(),lr=.012,weight_decay=.001)
    x,y,test,unseen=dataset()
    train=(~test).nonzero().flatten()
    gen=torch.Generator().manual_seed(seed+900)
    sample=torch.Generator().manual_seed(seed+1000)
    hist=[];begin=time.process_time()
    for i in range(1,601):
        rows=train[torch.randint(len(train),(64,),generator=gen)]
        z=x[rows]
        prob=model(z).softmax(1)
        with torch.no_grad():
            action=torch.multinomial(prob,1,generator=sample)
            v=action.flatten()
            out=pair[z[:,2]*4+z[:,3],v] if kind=='gate'else v
            ok=(out==y[rows]).float()
            # Both routes can yield the same answer. Do not reward either choice preferentially.
            useful=(z[:,2]!=z[:,3]).float() if kind=='gate'else torch.ones_like(ok)
        loss=(F.binary_cross_entropy(prob.gather(1,action).flatten(),ok,reduction='none')*useful).mean()
        opt.zero_grad();loss.backward();opt.step()
        if i in (1,5,10,20,40,80,150,300,450,600):
            with torch.no_grad():
                correct=predict(model,kind,x,pair)==y
                hist.append(dict(step=i,examples=i*64,train=int(correct[~test].sum()),cpu=round(time.process_time()-begin,6)))
    with torch.no_grad():
        got=predict(model,kind,x,pair)
        right=got==y
        return dict(params=sum(p.numel()for p in model.parameters()),curve=hist,
            all_ok=int(right.sum()),test_ok=int(right[test].sum()),unseen_ok=int(right[unseen].sum()),
            errors=x[~right].tolist(),weights={k:w.tolist()for k,w in model.state_dict().items()}),got
def run(dest):
    dest.mkdir(exist_ok=True,parents=True)
    x,y,test,unseen=dataset()
    summary=dict(environment=dict(torch=str(torch.__version__),python=platform.python_version()),
                 train=int((~test).sum()),held=int(test.sum()),unseen=int(unseen.sum()),models=[])
    for seed in (2601,2602,2603):
        unary,pair,h=derive(seed-200)
        gate,c=fit(seed,'gate',pair);flat,b=fit(seed,'flat',pair)
        assert gate['params']==50
        ref=torch.tensor(list(itertools.product(range(4),repeat=4)))
        stats=dict(seed=seed,reader=seed-200,source_sha256=h,word_ok=int((ref==unary).sum()),
            route_ok=int((pair==ref[:16,2:]).sum()),gate=gate,flat=flat)
        save(dest/f'{seed}.json',dict(roots=old.ROOTS,word=unary.tolist(),routes=pair.tolist(),
                 branch=c.tolist(),control=b.tolist(),**stats))
        summary['models'].append({k:v for k,v in stats.items()if k not in ['gate','flat']}|
                {k:{f:t for f,t in stats[k].items() if f not in ['weights','errors']}for k in ['gate','flat']})
        print(seed,stats['word_ok'],stats['route_ok'],gate['test_ok'],gate['all_ok'],flat['test_ok'],flat['all_ok'],flush=True)
    save(dest/'training.json',summary)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dest',type=Path,nargs='?',default=Path('runs'))
    run(**vars(p.parse_args()))
