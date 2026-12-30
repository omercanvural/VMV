"""Independent, exploratory text-input replay across the finite grammar and word space."""
from encoding25 import *
import argparse,numpy as np,itertools
from evaluate import savecsv
def language(r):
    # Single function on the speaker side. Encode a group of three positions as a letter.
    out=[]
    for b in [1,2,4]:
        if max(r)<b:break
        out.append(''.join(ROOTS[sum(w for v,w in zip(r[j:j+3],[4,2,1]) if v&b)]for j in [0,3]))
    return out
def inputs(wire,flip):
    # The reader receives only characters and their order. No integer mask is an input here.
    return torch.tensor([[[ROOTS.index(c)+1 for c in (s[::-1] if flip else s)] for s in item]+
                         [[0,0]]*(3-len(item))for item in wire])
def from_letters(body,x,ids):
    q=body.ff(body.query(body.reply.letters(ids).flatten(-2).transpose(1,2)))
    a=((q@body.key.T)/(q.size(2)**.5)).masked_fill((x[:,:,0]==4)[:,None],-1e4).softmax(-1)
    return body.out(body.post((a.unsqueeze(-1)*body.symbol(x.transpose(1,2))).sum(2))).argmax(-1)
@torch.inference_mode()
def run(root,check):
    routes=[r for n in range(2,7)for r in itertools.product(range(n),repeat=6)if len(set(r))==n]
    assert len(routes)==4682
    wire=[language(r) for r in routes]
    identifiers=inputs(wire,False)
    r=torch.tensor(routes)
    assert torch.equal(identifiers,LETTERS[game.planes(r)])
    changed=(identifiers!=identifiers.flip(-1)).any((1,2))
    # All word tables in lexical order. Each input digit appears at least once.
    strings=[''.join(p)for p in itertools.product(ROOTS,repeat=2)]
    char=torch.tensor([[ROOTS.index(c)+1 for c in s]for s in strings])
    functions=torch.tensor(list(itertools.product(range(4),repeat=4)))
    initial=torch.tensor([[0,1,2,3,0,1]]).expand(256,6)
    truth=functions.gather(1,initial)
    rows=[];archive={}
    for seed in SEEDS:
        reader=load(root,seed);legacy=load(root,seed,'old')
        standard=reader.execute('word',initial,char)
        word_flip=reader.execute('word',initial,char.flip(1))
        assert torch.equal(standard,legacy.execute('word',initial,char))
        row=dict(seed=seed,words=int((standard==truth).all(1).sum()),word_flip=int((word_flip==truth).all(1).sum()),
                 changed=int(changed.sum()))
        for kind in ['legacy','roots','reverse']:
            pred=[]
            for values in [torch.arange(6)%4,torch.arange(6)//4]:
                x=values[None,:,None].expand(len(r),6,6).masked_fill(torch.arange(6)[None,:,None]>r.amax(1)[:,None,None],4)
                if kind=='legacy':out=legacy.execute('grammar',x,game.planes(r))
                else:
                    out=from_letters(reader.body['grammar'],x,inputs(wire,kind=='reverse'))
                    if kind=='roots':assert torch.equal(out,reader.execute('grammar',x,game.planes(r)))
                pred.append(out)
            ans=pred[0]+4*pred[1]
            ok=(ans==r).all(1)
            row[kind]=int(ok.sum());row[kind+'_changed']=int(ok[changed].sum())
            archive[kind+str(seed)]=ans.numpy().astype('i1')
        rows.append(row)
    if check:
        assert game.read(root/'strings.json')==rows
        with np.load(root/'strings.npz')as z:
            for key in archive:assert np.array_equal(z[key],archive[key])
    else:
        game.dump(root/'strings.json',rows);np.savez_compressed(root/'strings.npz',**archive)
    print(rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--check',action='store_true')
    run(**vars(p.parse_args()))
