"""Selection on training words only, followed by frozen tests on new word and route cohorts."""
from encoding25 import *
from benchmark import targets,play,savecsv,logsum
import argparse,numpy as np,csv
@torch.inference_mode()
def ask_word(net,x,answers,length):
    m=answers.masked_fill(torch.arange(2)[None]>=length[:,None],0)
    live=torch.ones(len(m),dtype=torch.bool)
    invalid=~live;cost=torch.zeros(len(m),dtype=torch.long)
    for _ in range(3):
        if not live.any():break
        q=net.choose('word',x,m)
        rows=torch.where(live&(q!=0))[0];cols=q[rows]-1
        cost[rows]+=1
        invalid[rows[m[rows,cols]!=0]]=True
        m[rows,cols]=answers[rows,cols]
        live=live&(q!=0)&~invalid
    assert not live.any()
    pred=net.execute('word',x,m)
    pred[invalid]=-1
    return pred,cost,invalid
def fitness(net):
    lib=game.corpus()['train']['word'].repeat_interleave(8,0)
    x=torch.randint(4,(len(lib),6),generator=torch.Generator().manual_seed(250437))
    a=game.pairs(lib);y=lib.gather(1,x)
    table=torch.zeros(16,3,dtype=torch.long)
    for l in range(3):
        pred,t,_=ask_word(net,x,a,torch.full((len(lib),),l))
        reward=50*(pred==y).all(1).long()-(1+2*t)
        table[:,l].index_add_(0,a[:,0]-1,reward)
    return table.numpy()
def evolve(net):
    score=fitness(net);winners=[];history=[]
    for line in range(8):
        rng=np.random.default_rng(25300+line)
        parent=np.zeros(16,dtype=int);path=[parent]
        for g in range(1,9):
            options=[parent]
            for _ in range(4):
                child=parent.copy();child[rng.choice(16,3,replace=False)]=rng.integers(0,3,3)
                options.append(child)
            values=[int(score[np.arange(16),p].sum())for p in options]
            best=int(np.argmax(values));parent=options[best];path.append(parent)
            history.append(dict(line=line,g=g,candidates=[game.code(p)for p in options],scores=values,winner=best))
        winners.append(np.stack(path))
    return torch.tensor(np.stack(winners)),history
def cohorts():
    split=game.corpus()['test']
    rng=np.random.default_rng(250521)
    allroutes=np.concatenate([split[n].numpy()for n in range(2,7)])
    batches=np.array_split(rng.permutation(allroutes),8)
    for g,r in enumerate(batches,1):
        lib=split['word'][(g-1)*6:g*6].numpy()
        routes=np.repeat(r,32,axis=0);tables=[]
        for pat in routes:
            n=int(max(pat))+1
            tables.append(np.pad(lib[rng.choice(6,n,replace=False)],((0,6-n),(0,0)),constant_values=-1))
        yield g,torch.tensor(routes),torch.tensor(np.stack(tables)),torch.tensor(rng.integers(0,4,(len(routes),6)))
@torch.inference_mode()
def test(net,genes,batch):
    g,r,tab,s=batch
    y=targets(r,tab,s)
    ix,jx=torch.where(tab[:,:,0]>=0);a=game.pairs(tab[ix,jx])
    x=s[ix];ans=game.planes(r)
    preds=[];counts=[];bad=[]
    for l in range(3):
        p,t,b=ask_word(net,x,a,torch.full((len(a),),l))
        preds.append(p);counts.append(t);bad.append(b)
    # Compare the same number of trials in each condition. Identical conditions use one pass.
    mats=torch.cat([torch.zeros((1,16),dtype=torch.long),torch.full((1,16),2),genes[:,g],genes[:,-1]])
    unique,inverse=mats.unique(dim=0,return_inverse=True)
    p=torch.stack(preds);t=torch.stack(counts);b=torch.stack(bad)
    ypred=[];word=[];gram=[];lengths=[];errors=[]
    for gene in unique:
        size=gene[a[:,0]-1];loc=(size,torch.arange(len(a)))
        v=torch.full((len(s),6,6),4,dtype=torch.long);v[ix,jx]=p[loc].clamp_min(0)
        invalid=torch.zeros(len(s),dtype=torch.long).index_add_(0,ix,b[loc].long())>0
        chosen=torch.zeros(len(s),dtype=torch.long).index_add_(0,ix,t[loc])
        out,q,qbad,_,_=play(net,'grammar',v,ans)
        invalid|=qbad;out[invalid]=-1
        ypred.append(out);word.append(chosen);gram.append(q)
        lengths.append(size.bincount(minlength=3));errors.append(invalid)
    val=[torch.stack(v)[inverse]for v in [ypred,word,gram,lengths,errors]]
    rows=[]
    for j in range(len(mats)):
        method='founder' if j==0 else 'full' if j==1 else 'evolved' if j<10 else 'final'
        turns=logsum(val[1][j])+logsum(val[2][j])
        rows.append(dict(g=g,line=-1 if j<2 else (j-2)%8,method=method,n=len(s),words=len(a),
            spelling=game.code(mats[j].tolist()),correct=logsum((val[0][j]==y).all(1)),
            anonymous=int(val[3][j,0]),partial=int(val[3][j,1]),complete=int(val[3][j,2]),
            word_questions=logsum(val[1][j]),grammar_questions=logsum(val[2][j]),
            invalid=logsum(val[4][j]),exchanges=turns,wire=len(a)+2*turns))
    return rows,dict(target=y.numpy().astype('i1'),pred=val[0].numpy().astype('i1'),w=val[1].numpy().astype('i1'),q=val[2].numpy().astype('i1'))
def run(root,check):
    genes,history=evolve(load(root,2401))
    dest=root/'evolution';dest.mkdir(exist_ok=True)
    if check:assert game.read(dest/'selection.json')==history
    else:game.dump(dest/'selection.json',history)
    for seed in SEEDS:
        net=load(root,seed);rows=[]
        for item in cohorts():
            totals,raw=test(net,genes,item);rows.extend(totals)
            fn=dest/f'{seed}-{item[0]}.npz'
            if check:
                with np.load(fn)as s:
                    for k in raw:assert np.array_equal(s[k],raw[k])
            else:np.savez_compressed(fn,**raw)
        out=dest/f'{seed}.csv'
        if check:
            with out.open()as f:assert list(csv.DictReader(f))==[{k:str(v)for k,v in a.items()}for a in rows]
        else:savecsv(out,rows)
        print('Checked' if check else 'Saved',seed,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--check',action='store_true')
    run(**vars(p.parse_args()))
