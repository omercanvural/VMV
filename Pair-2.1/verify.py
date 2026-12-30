"""Offline reproducibility checks with no network requests. Run with assertions enabled."""
from assess import *
from core import pack,unpack_packed
from protocol import INDEX,CORE
def verify_line(job):
    root,k=job;d=root/str(k)
    data=world(256)
    patterns={structure(g[0].tolist())[0]for g in data['train']}
    initial=founder(k)
    for b in BRANCHES:
        q=initial
        for j in range(6):
            path=d/b
            p=policy(path/f'{j}.json')
            assert p.export()==q.export()
            rec=read(path/f'trace{j+1}.json')
            cand=rec['candidates']
            choice=min([i for i,r in enumerate(cand)if 'loss'in r],key=lambda i:(not cand[i]['eligible'],cand[i]['loss']))
            assert rec['choice']==choice
            if b=='guard' and choice:assert min(cand[choice]['dev'])>=.96*432
            feed,_=lesson(data,rec['seed'],rec['training']['curve'][-1][0]//N,cover=True)
            heard=np.vstack([speak(p,g)[order]for g,order,_,_ in feed])
            net=load(path/f'{j}.npz')
            recovered=certify(invert(net,heard),256,patterns)
            assert recovered.export()==p.export()
            key=21000000+1000*(k-1800)+j*10
            rng=np.random.default_rng(key)
            context(np.vstack(data['dev']),rng)
            q=list(propose(recovered,data,rng))[choice][1]
            assert q.export()==read(path/f'{j+1}.json')
            assert all(q.lex[x]==initial.lex[x]for x in CORE)
    results=run_eval((root,k))
    for group,name in zip(results,['native','portable','lineage']):
        orig=[row for row in rows(root/(name+'.csv'))if int(row['line'])==k]
        assert orig==[{key:str(val)for key,val in row.items()}for row in group]
    for i in range(8):
        h=read(d/f'train{i}.json');seed=h['seed']
        for n,log in h['native'].items():
            s=[q[1]>=432*.95 for q in log['curve']]
            assert len(s)==30
            hit=next(((a+1)*432 for a in range(2,30)if all(s[a-2:a+1])),None)
            assert hit==log['hit']
            record=next(r for r in rows(root/'learners.csv')if int(r['seed'])==seed and r['format']==n)
            assert record['hit']==str(hit or '')
            if i==0:
                x=speak(natives(root,k)[n],data['test'])
                net=load(d/f'{n}-new.npz')
                _,st,y,truth=tasks(seed+1000000)
                right=sum(int((observe(net,x,st[a:a+756])[0].argmax(2)==y[a:a+756]).all(1).sum())for a in range(0,len(y),756))
                assert right==int(record['correct'])
        core,hit,curve,_=teach_core(seed)
        assert hit and curve==h['core']
        for key,val in load(d/f'core{i}.npz').items():np.testing.assert_allclose(val,core.net[key],atol=1e-6)
    for f in ['free','guard','extended']:
        raw=read(d/f'{f}-wire.json')
        base=read(d/'V2-wire.json')['header']
        assert patch(base,raw['delta'])==raw['header']
        c=Core(KEYS).install(raw['header'])
        packed=read(d/'extended-packed.json'if f=='extended'else root/'1800/original-packed.json')
        for t,m,p in zip(raw['messages'],raw['inline'],packed,strict=True):
            assert c.unpack(t)==c.unpack_inline(m)==unpack_packed(p)
            assert pack(c.unpack(t))==p
    return k
def run_audit(root,workers):
    assert __debug__
    for file,(_,digest)in read(BASE/'past/sources.json').items():
        assert hashlib.sha256((BASE/file).read_bytes()).hexdigest()==digest
    with ProcessPoolExecutor(workers)as pool:assert list(pool.map(verify_line,[(root,k)for k in SEEDS]))==list(SEEDS)
    a=Core(KEYS)
    assert len(a.ops)==256
    fresh=rows(root/'fresh.csv')
    assert len(fresh)==len(set(r['packed']for r in fresh))==12992
    for r in fresh:
        seq=unpack_packed(r['packed'])
        nums=''.join(f'{sum(z*4**(3-i)for i,z in enumerate(a.ops[j])):03}'for j in seq)
        assert r['explicit']==nums
    assert len(rows(root/'native.csv'))==784
    print('PASS · 80 archived networks, 96 promotions and edits, 256 learner logs, 32 native checkpoints, 64 core replays, 12,992 extra meanings.')
if __name__=='__main__':
    opt=arguments()
    run_audit(opt.root,opt.workers)
