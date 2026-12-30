"""Check split isolation, question choices, stored scores, and replay cold historical commands."""
from challenge import *
import hashlib,tempfile
from report import table
def check_split():
    for row in (DATA/'checksums.txt').read_text().splitlines():
        digest,fn=row.split('  ')
        assert hashlib.sha256((DATA/fn).read_bytes()).hexdigest()==digest
    old=readz(DATA/'paired.gz')
    used={t['route'] for t in old}
    for k in range(1800,1808):
        for ep in readz(DATA/f'line{k}.gz'):used.update(ep['routes'])
    assert used==set(read(DATA/'excluded.json'))
    mask=set()
    for part in corpus().values():
        z=set(code(r)for n in range(2,7)for r in part[n].tolist())
        w=set(code(r)for r in part['word'].tolist())
        assert used.isdisjoint(z) and mask.isdisjoint(w)
        used.update(z);mask.update(w)
    assert len(used)==4682 and len(mask)==256
    return old
def individual(agent,case):
    values=[int(v)for v in case['values']]
    x=torch.full((1,6,6),4)
    for j,z in enumerate(values):x[0,j]=z
    current=torch.zeros((1,3),dtype=torch.long);log=[]
    replies=dict(case['turns'])
    while True:
        decision=int(agent.choose('grammar',x,current))
        if decision==0:break
        q=str(6+decision)
        if q not in replies or current[0,decision-1]:return None,log+[q+'!']
        current[0,decision-1]=ABC.index(replies[q])+1
        log.append(q+replies[q])
    return code(agent.execute('grammar',x,current)[0].tolist()),log
@torch.inference_mode()
def check(root,deep=False):
    cases=check_split()
    typed=[]
    for seed in SEEDS:
        d=root/str(seed)
        raw=agent_from(d)
        old={k:v.clone()for k,v in raw.body.state_dict().items()}
        assert sum(p.numel()for p in raw.parameters())==19897
        for kind in PRICES:
            model=agent_from(d,kind)
            assert all(torch.equal(v,old[k])for k,v in model.body.state_dict().items())
            rows=readz(d/kind/'paired-results.gz')
            for case,record in zip(cases,rows,strict=True):
                assert case['target']==''.join(case['values'][int(i)]for i in case['route'])
                obs,questions=individual(model,case)
                assert obs==record['autonomous']and questions==record['turns']
                assert record['target']==case['target']==record['programmed']
            stat=read(d/kind/'metrics.json')['paired']
            assert sum(row['target']==row['autonomous']for row in rows)==stat['autonomous']['correct']
            assert sum(len(row['turns'])for row in rows)==stat['exchanges']
            hist=table(d/kind/'historical.csv')
            for entry in hist:
                k=entry['line'];g=entry['generation']
                file=d/kind/f'{k}-{g}.npz'
                if file.exists():
                    saved=np.load(file);original=np.load(DATA/f'test{k}.npz')
                    goal=TABLE[original['p'][None],original['s']].reshape(-1,6)
                    assert int((saved['out']==goal).all(1).sum())==entry['correct']
                    assert int((saved['w']>0).sum()+(saved['q']>0).sum())==entry['total']==int(saved['turns'].sum())
                if deep or (k==1800 and g==6):
                    with tempfile.TemporaryDirectory() as tmp:
                        re=history(model,k,g,Path(tmp),file.exists())
                        assert re==entry
                        if file.exists():
                            check=np.load(Path(tmp)/file.name)
                            for key in saved.files:assert np.array_equal(saved[key],check[key])
            if kind=='base':
                val,new=joint(model,*tasks())
                assert val==read(root/'challenge.json')['seeds'][str(seed)]['joint']
                with np.load(d/kind/'challenge.npz')as z:
                    for key,a in new.items():assert np.array_equal(z[key],a)
                typed.append(stat['autonomous']['correct'])
        print('Verified',seed,flush=True)
    print('Passed all split, replay and label checks.',typed)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',nargs='?',type=Path,default=Path('runs'));a.add_argument('--deep',action='store_true')
    check(**vars(a.parse_args()))
