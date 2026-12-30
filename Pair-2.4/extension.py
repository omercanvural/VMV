"""Exploratory tests of length transfer and matched online question selection."""
from challenge import *

def shorter(width):
    assert 2<=width<6
    rng=np.random.default_rng(241000+width)
    lib=corpus()['test']['word'].numpy()
    routes=[];tabs=[];starts=[]
    for n in range(2,width+1):
        for pat in itertools.product(range(n),repeat=width):
            if len(set(pat))!=n:continue
            for _ in range(32):
                tab=lib[rng.choice(len(lib),n,replace=False)]
                starts.append(rng.integers(4,size=width))
                routes.append(pat)
                tabs.append(np.pad(tab,((0,6-n),(0,0)),constant_values=-1))
    r,t,s=[torch.from_numpy(np.stack(v)).long() for v in (routes,tabs,starts)]
    # Check alphabet membership and recoverability independently of the neural agent.
    m=planes(r)
    assert m.min()>=0 and m.max()<=62
    shifts=torch.arange(width-1,-1,-1)
    recovered=((m[:,None]>>shifts[None,:,None])&1)@torch.tensor([1,2,4])
    assert torch.equal(recovered,r)
    return r,t,s

def matched(root):
    cases=readz(DATA/'paired.gz')
    archive=readz(DATA/'online.gz')
    assert len(archive)==108 and [a['idx']for a in archive]==list(range(108))
    results=[]
    def record(label,complete,correct):
        both=lambda a:sum(i and j for i,j in zip(a[::2],a[1::2]))
        results.append(dict(receiver=label,trials=len(correct),pairs=len(correct)//2,
            complete=sum(complete),complete_pairs=both(complete),correct=sum(correct),correct_pairs=both(correct)))
    assert all(a['target']==c['target'] and all(q in c['turns'] for q in a['turns'])
               for a,c in zip(archive,cases))
    record('Q4+program',[r['status']=='complete'for r in archive],[r['pred']==r['target']for r in archive])
    for seed in SEEDS:
        runs=readz(root/str(seed)/'base'/'paired-results.gz')
        full=[];ok=[]
        for a in archive:
            r=runs[a['idx']];c=cases[a['idx']]
            assert c['target']==r['target']
            full.append(sorted(r['turns'])==sorted(q+t for q,t in c['turns'])and 0 in r['decisions'])
            ok.append(r['autonomous']==r['target'])
        record(str(seed),full,ok)
    return results

@torch.inference_mode()
def extension(root,check):
    def csvfile(name,rows):
        if check:
            with (root/name).open() as f:
                assert list(csv.DictReader(f))==[{k:str(v)for k,v in row.items()}for row in rows]
        else:savecsv(root/name,rows)
    csvfile('online.csv',matched(root))
    rows=[]
    for seed in SEEDS:
        net=agent_from(root/str(seed),'base')
        for w in range(2,6):
            score,arr=joint(net,*shorter(w))
            rows.append(dict(seed=seed,width=w,routes=score['n']//32,**score))
            path=root/str(seed)/'base'/f'length-{w}.npz'
            if check:
                with np.load(path)as saved:
                    for k,v in arr.items():assert np.array_equal(v,saved[k])
            else:np.savez_compressed(path,**arr)
    csvfile('length.csv',rows)
    print('Checked' if check else 'Wrote','online and short-command results')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path,nargs='?',default=Path('runs'))
    p.add_argument('--check',action='store_true');extension(**vars(p.parse_args()))
