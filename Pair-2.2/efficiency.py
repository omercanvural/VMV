"""Paired replay. Eliminate partial chains that merge inputs which must stay distinct."""
from trials import *
from chain import explore
from small_source import SMALL
from network import Frozen

def run(root):
    rows=[]
    for line in LINES:
        for t in SMALL:
            m=Frozen(line,t,'small')
            for j,r in enumerate(records(root/str(line)/f'small-{t}.csv')):
                # Reconstruct only the behavioral target of each recorded dialogue.
                target=[0,1,2,3,0,0]
                for w in r['path']:
                    target=m.direct(np.full((1,6),ABC.index(w)),np.array([target]))[0]
                target=np.array(target[:4])
                trials={}
                for prune in [bool(j%2),not bool(j%2)]:
                    start=time.process_time_ns()
                    path,n=explore(m,target,prune=prune)
                    elapsed=(time.process_time_ns()-start)/1000
                    assert spell(path)==r['path']
                    trials[prune]=(n,elapsed)
                n,us=trials[False];np2,us2=trials[True]
                assert n==int(r['probes']) and np2<=n
                rows.append(dict(line=line,reader=t,episode=j,probes=n,pruned=np2,us=us,pruned_us=us2))
            m.verify()
    csvfile(root/'efficiency.csv',rows)
    for col in ['probes','pruned','us','pruned_us']:
        vals=[r[col]for r in rows]
        print(col,np.mean(vals),np.median(vals),np.percentile(vals,90),max(vals))
if __name__=='__main__':run(opts().root)
