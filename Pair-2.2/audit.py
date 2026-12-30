"""Measure residual ambiguity and repeat all small-reader trials with no example."""
from semantic import dataset,SMALL
from trials import *
from chain import learn
def run(job):
    root,k=job
    f=speaker_policy(k,'speaker')
    post=Frozen(k,'speaker')
    tasks=list(dataset(k))
    uncertainty=[]
    for word,focus,cs in tasks:
        seq,s,y,_=cs[0]
        x=np.unique(s[seq==word])
        # Diagnostic oracle only. No access by the learner to these counts or tables.
        pool=full.tables[OPS[21:]]
        matches=np.all(pool[:,x]==full.tables[word,x],axis=1)
        uncertainty.append(int(matches.sum()))
    out=[]
    for tag in SMALL:
        old=Frozen(k,tag,'small')
        warm=records(root/str(k)/f'small-{tag}.csv')
        for j,(w,focus,_)in enumerate(tasks):
            path,turns,cost,evidence=learn(old,Speaker(post,f.lex[w]).reply,focus)
            assert len(turns)==2 and spell(path)==warm[j]['path'] and evidence==0
            out.append(dict(line=k,reader=tag,episode=j,focus=focus,
                compatible=uncertainty[j],seen=int(warm[j]['seen']),q=' '.join(q+'.'+v for q,v in turns),
                rounds=len(turns),path=spell(path),probes=cost))
        old.verify()
    post.verify()
    csvfile(root/str(k)/'small-cold.csv',out)
    return len(out)
if __name__=='__main__':
    a=opts()
    with ProcessPoolExecutor(a.workers)as pool:
        print('Two rounds with the same sequence',sum(pool.map(run,[(a.root,k)for k in LINES])))
    rows=[r for k in LINES for r in records(a.root/str(k)/'small-cold.csv')]
    for i in range(1,5):
        left=[int(r['compatible'])for r in rows if int(r['seen'])==i]
        print('Known states, episodes, minimum and maximum remaining',i,len(left),min(left),max(left))
