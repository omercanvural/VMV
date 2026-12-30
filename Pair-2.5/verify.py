"""Independent integrity, text, archived replay, split, summary and selection checks."""
from encoding25 import *
import csv,hashlib,sys,numpy as np,argparse
import report,benchmark,rotate,evolution,strings25
from evaluate import TABLE
from challenge import tasks
def verify(root,deep):
    for row in (UP/'data/checksums.txt').read_text().splitlines():
        digest,name=row.split('  ')
        assert hashlib.sha256((UP/'data'/name).read_bytes()).hexdigest()==digest
    for ln in (HERE/'upstream.sha256').read_text().splitlines():
        digest,name=ln.split('  ')
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest
    counts=benchmark.TOKEN
    assert len(ROOTS)==len(set(ROOTS))==16
    for v in list(game.ABC)+[a+b for a in ROOTS for b in ROOTS]:
        assert all(len(t)==1 for t in counts[v])
    used=set(game.read(UP/'data/excluded.json'));functions=set()
    for group in game.split().values():
        r={game.code(row)for k in range(2,7)for row in group[k].tolist()}
        w=set(map(game.code,group['word'].tolist()))
        assert used.isdisjoint(r)and functions.isdisjoint(w)
        used|=r;functions|=w
    assert len(used)==4682 and len(functions)==256
    assert len(set(map(game.code,tasks()[0].tolist())))==462
    revealed=set()
    for g,r,tab,s in evolution.cohorts():
        f={game.code(x)for x in tab[tab[:,:,0]>=0].tolist()}
        assert len(f)==6 and not revealed&f;revealed|=f
    assert revealed==set(map(game.code,game.split()['test']['word'].tolist()))
    for seed in SEEDS:
        nets={k:load(root,seed,k)for k in ('old','new')}
        for part in ('body','policy'):
            for key,w in getattr(nets['old'],part)['word'].state_dict().items():
                assert torch.equal(getattr(nets['new'],part)['word'].state_dict()[key],w)
        if deep:benchmark.evaluate_seed(root,seed,True)
        else:
            dest=root/str(seed)
            obs=benchmark.pairs(nets)
            for fn,rows in [('paired.csv',obs),('novel.csv',benchmark.evaluate(nets,tasks())[0])]:
                assert report.read(dest/fn)==[{k:str(v)for k,v in r.items()}for r in rows]
            for g in [0,6]:
                k=1800+seed-2401
                obs,raw=benchmark.evaluate(nets,*benchmark.history(k,g))
                saved=[r for r in report.read(dest/'historical.csv')if int(r['line'])==k and int(r['generation'])==g]
                for row,savedrow in zip(obs,saved,strict=True):
                    assert all(str(v)==savedrow[t]for t,v in row.items()if v!='')
        print('Checked',seed,flush=True)
    for i in range(8):rotate.run(root,i,True)
    strings25.run(root,True);evolution.run(root,True);report.report(root,True)
    print('Verification passed',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--deep',action='store_true')
    verify(**vars(p.parse_args()))
