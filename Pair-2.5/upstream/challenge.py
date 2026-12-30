"""Fresh joint test, with no historical layouts and no word meaning used in acquisition."""
from evaluate import *
def unseen():
    return sorted(set(range(1,63))-set(planes(torch.cat([corpus()['train'][n]for n in range(2,7)])).flatten().tolist()))
def tasks(part='test'):
    rng=np.random.default_rng(240994)
    lib=corpus()[part]['word'].numpy()
    routes=[];tabs=[];starts=[]
    for n in range(2,7):
        for r in corpus()[part][n].numpy():
            for j in range(32):
                a=lib[rng.choice(len(lib),n,replace=False)]
                starts.append(rng.integers(4,size=6))
                routes.append(r)
                tabs.append(np.pad(a,((0,6-n),(0,0)),constant_values=-1))
    return [torch.from_numpy(np.stack(t)).long() for t in (routes,tabs,starts)]
@torch.inference_mode()
def joint(model,routes,tab,start):
    ans=planes(routes)
    # Preserve learned execution and stop decisions. Ground truth is only for scoring.
    n,k=start.shape
    iw,slot=torch.where(tab[:,:,0]>=0)
    words=tab[iw,slot]
    s=start[iw];w=pairs(words)
    out=[]
    for z,m in zip(s.split(4096),w.split(4096)):out.append(play(model,'word',z,m))
    wp,wt,wb,wa,wm=[torch.cat(g)for g in zip(*out)]
    predicted=torch.full((n,6,k),4,dtype=torch.long)
    predicted[iw,slot]=wp.clamp_min(0)
    truth=tab.gather(1,routes[:,:,None].expand(-1,-1,4)).gather(2,start[:,:,None]).squeeze(-1)
    result,turn,bad,act,seen=play(model,'grammar',predicted,ans)
    bad=bad|(torch.zeros(n,dtype=torch.long).index_add_(0,iw,wb.long())>0)
    result[bad]=-1
    cold=torch.isin(ans,torch.tensor(unseen())).any(1)
    ok=(result==truth).all(1)
    wt_sum=torch.zeros(n,dtype=torch.long).index_add_(0,iw,wt)
    count=(ans!=0).sum(1)+2*(tab[:,:,0]!=-1).sum(1)
    score=dict(n=n,correct=logsum(ok),all_replies_seen=logsum(~cold),seen_correct=logsum(ok&~cold),
           unfamiliar=logsum(cold),unfamiliar_correct=logsum(cold&ok),requests=logsum(turn+wt_sum),
           baseline=logsum(count),invalid=logsum(bad),words_correct=logsum((wp==words.gather(1,s)).all(1)),words=len(iw))
    return score,dict(output=result.numpy().astype('i1'),w=wa.numpy().astype('i1'),q=act.numpy().astype('i1'),
                        cold=cold.numpy(),target=truth.numpy().astype('i1'),count=(turn+wt_sum).numpy().astype('i1'))
def speed(model):
    # Single-example CPU. Includes loop and decision overhead, excludes network latency and speaker generation.
    c=readz(DATA/'paired.gz')
    def make(r):
        values=torch.full((1,6,6),4,dtype=torch.long)
        values[0,:r['n']]=torch.tensor([int(z)for z in r['values']])[:,None]
        ans=torch.zeros((1,3),dtype=torch.long)
        for q,a in r['turns']:ans[0,int(q)-7]=ABC.index(a)+1
        return values,ans
    batches=list(map(make,c))
    functions={'agent':lambda x,a:play(model,'grammar',x,a)[0],
            'supplied':lambda x,a:model.execute('grammar',x,a),'programmed':programmed}
    stats={}
    for name,fn in functions.items():
        for x,a in batches[:8]:fn(x,a)
        us=[]
        for _ in range(3):
            for x,a in batches:
                t=time.process_time_ns();fn(x,a);us.append((time.process_time_ns()-t)/1000)
        stats[name]=dict(cpu_us_median=round(float(np.median(us)),3),cpu_us_p90=round(float(np.quantile(us,.9)),3))
    return stats
@torch.inference_mode()
def run(root):
    missing=unseen()
    cases=readz(DATA/'paired.gz')
    xx=tasks();summary={}
    for s in SEEDS:
        net=agent_from(root/str(s),'base')
        score,d=joint(net,*xx)
        np.savez_compressed(root/str(s)/'base'/'challenge.npz',**d)
        paired=readz(root/str(s)/'base'/'paired-results.gz')
        group=Counter()
        for c,o in zip(cases,paired):
            has=any(ABC.index(a)+1 in missing for q,a in c['turns'])
            group['missing'if has else'seen']+=1
            group['missing_correct'if has else'seen_correct']+=int(c['target']==o['autonomous'])
        summary[s]=dict(joint=score,paired=group,benchmark=speed(net))
        print(s,summary[s],flush=True)
    dump(root/'challenge.json',{'unseen':[ABC[j-1]for j in missing],'seeds':summary})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path,nargs='?',default=Path('runs'));run(p.parse_args().root)
