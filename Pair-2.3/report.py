"""Score the saved evidence. Keep model calls separate from the public protocol."""
from study import *
from qwen import score
import subprocess,itertools,collections
def exhaustive():
    rows=[]
    for n in range(2,7):
        codes=set();sizes=[]
        for r in itertools.product(range(n),repeat=6):
            if len(set(r))!=n:continue
            # Independent implementation of a deterministic six-output routing device.
            def respond(q):
                bit=int(q)-7
                num=0
                for i in r:num=2*num+((i//2**bit)%2)
                return BASE62[num-1]
            got,logs=infer(n,respond)
            assert tuple(got)==r
            codes.add(''.join(a for q,a in logs));sizes.append(len(logs))
        assert len(codes)==len(sizes)
        rows.append(dict(arity=n,patterns=len(codes),questions=max(sizes),single=n-1))
    return rows
def summarize(root):
    def tally(rs):return {k:sum(int(r[k])for r in rs)for k in list(rs[0])[2:]}
    rows=readcsv(root/'readers.csv')
    by={t:tally([r for r in rows if r['reader']==t])for t in TAGS}
    assert len(rows)==80
    total=tally(rows)
    all_tokens=list(BASE62)+['014','234']+[str(a)+str(b) for a,b in itertools.product(range(4),repeat=2)]
    proc=subprocess.run(['node',str(BASE/'tokens.mjs')],input=json.dumps([[t]for t in all_tokens])+'\n',capture_output=True,text=True,check=True)
    counts=dict(zip(all_tokens,json.loads(proc.stdout)))
    assert set(counts.values())=={1}
    tokenlog={'o200k_base':counts}
    qwen={}
    for key in ['q4','q8']:
        qp=root/key
        if (qp/'tokens.json').exists():
            qc={t:len(v)for t,v in read(qp/'tokens.json').items()}
            assert all(qc[x]==1 for x in BASE62)
            tokenlog[key]=qc
        if (qp/'summary.json').exists():
            qwen[key]=score(qp)
            assert qwen[key]==read(qp/'summary.json')
            for kind in ('ask','compact','expanded','route','blind'):
                rows=rdz(qp/(kind+'.json.gz'))
                qwen[key][kind]['inferences']=sum(not t.get('reused',False)for t in rows)
                if kind not in ('ask','blind'):
                    qwen[key][kind]['copied_example']=sum(t['answer']in ('131331','132031')for t in rows)
    save(root/'token_costs.json',tokenlog)
    observed=list(itertools.chain.from_iterable(rdz(root/str(k)/'V2.json.gz')for k in LINES))
    freq=collections.Counter(len(t['grammar'])for t in observed)
    fresh=collections.Counter(t['charged']for t in observed)
    # Full character inventory counts for numeric vs compressed question pairs.
    s=dict(full=total,primary=by['V2'],readers=by,role_rounds=dict(freq),session=dict(fresh),
           exhaust=exhaustive(),qwen=qwen)
    save(root/'summary.json',s)
    print(json.dumps({k:v for k,v in s.items()if k not in ('qwen','readers')}))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path,nargs='?',default=Path('runs'));summarize(a.parse_args().root)
