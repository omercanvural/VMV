"""Eight balanced tests of novel grammar replies. Both models see identical data."""
from encoding25 import *
from acquire import feedback
import time,argparse,numpy as np,hashlib
from evaluate import savecsv

def assigned(m,f):
    return (m!=0)&((m%8-m//8)%8==f)
def makefold(f):
    orig=game.split()['train'];kept={};tests=[]
    for n in range(2,7):
        a=orig[n];mask=assigned(game.planes(a),f).any(1)
        kept[n]=a[~mask];tests.append(a[mask])
        assert len(kept[n])>0
    exposed=set(game.planes(torch.cat(list(kept.values()))).flatten().tolist())-{0}
    assert not any((v%8-v//8)%8==f for v in exposed)
    for j in range(2):assert set(LETTERS[list(exposed),j].tolist())==set(range(1,9))
    return kept,torch.cat(tests)
def fit(f,kind,root):
    seed=2500+f;torch.manual_seed(seed)
    net=(Reader if kind=='new'else Agent)().body['grammar']
    opt=torch.optim.AdamW(net.parameters(),lr=.008,weight_decay=.001)
    log=[];crc=hashlib.sha256();start=time.process_time()
    for i in range(1,1201):
        x,v,y=game.supply('grammar',192)
        m=v.masked_fill((torch.rand(v.shape)<.45)&(torch.rand((192,1))<.20),0)
        for tensor in (x,m,y):crc.update(tensor.numpy().tobytes())
        loss=feedback(net(x,m),y)
        opt.zero_grad();loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),2)
        opt.step()
        if i%100==0:log.append(dict(step=i,loss=loss.item()))
    game.dump(root/f'{f}-{kind}.json',dict(fold=f,seed=seed,kind=kind,training_digest=crc.hexdigest(),
              cpu_s=time.process_time()-start,curve=log))
    torch.save(net.state_dict(),root/f'{f}-{kind}.pt')
@torch.inference_mode()
def score(f,kind,root,test,check):
    net=(Reader if kind=='new'else Agent)().body['grammar']
    net.load_state_dict(torch.load(root/f'{f}-{kind}.pt',weights_only=True))
    m=game.planes(test)
    n=test.amax(1)+1
    # Two base-four probes uniquely identify all six operands, even when one answer is constant.
    predictions=[]
    for z in (torch.arange(6)%4,torch.arange(6)//4):
        x=z[None,:,None].expand(len(test),6,6).masked_fill(
            torch.arange(6)[None,:,None]>=n[:,None,None],4)
        predictions.append(net(x,m).argmax(-1))
    pred=predictions[0]+4*predictions[1]
    ok=(pred==test).all(1)
    a=dict(route=test.numpy().astype('i1'),result=pred.numpy().astype('i1'))
    dest=root/f'{f}-{kind}.npz'
    if check:
        with np.load(dest)as d:
            for k in a: assert np.array_equal(d[k],a[k])
    else:np.savez_compressed(dest,**a)
    return dict(fold=f,seed=2500+f,kind=kind,train=3700-len(test),held=len(test),
        novel_masks=len(set(m[assigned(m,f)].tolist())),correct=int(ok.sum()),positions=int((pred==test).sum()))
def run(root,f,check):
    root=root/'folds';root.mkdir(exist_ok=True,parents=True)
    kept,test=makefold(f)
    game.corpus()['train'].update(kept)
    rows=[]
    for kind in ['old','new']:
        if not check:fit(f,kind,root)
        rows.append(score(f,kind,root,test,check))
        print(rows[-1],flush=True)
    assert game.read(root/f'{f}-new.json')['training_digest']==game.read(root/f'{f}-old.json')['training_digest']
    if check:assert rows==game.read(root/f'{f}.json')
    else:game.dump(root/f'{f}.json',rows)
    game.corpus.cache_clear()
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path)
    p.add_argument('--fold',type=int,choices=range(8));p.add_argument('--check',action='store_true')
    a=p.parse_args();rows=[]
    for f in ([a.fold] if a.fold is not None else range(8)):rows.extend(run(a.root,f,a.check))
    if a.fold is None and not a.check:savecsv(a.root/'folds.csv',rows)
