"""Historical speakers, always-query baseline, paired Qwen tasks and blind tests."""
from game import *
from control import agent_from
from run import SEEDS,PRICES
from dialogue import play,transcript
from collections import Counter
import argparse,csv,time
torch.set_num_threads(1)
env=np.load(DATA/'actions.npz')
TABLE=env['table'];OPS=env['ops']
SYMBOLS=read(DATA/'alphabet.json')
def savecsv(path,records):
    with path.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        w.writeheader();w.writerows(records)
def logsum(t):return int(t.long().sum())
def sortedkeys(c):return {str(k):c[k]for k in sorted(c)}
def frozen(c):return {k:v.detach().cpu().numpy()for k,v in c.state_dict().items()}

def programmed(values,answers):
    # VMV 2.3 reference decoder, never imported by learner.py or dialogue.py.
    shifts=torch.arange(5,-1,-1)
    route=((answers[:,None,:]>>shifts[None,:,None])&1)@torch.tensor([1,2,4])
    return lookup(values,route)
def coverage(x,mode):
    if mode=='word':return torch.stack([(x<2).any(1),(x>=2).any(1)],1)
    # Only a conservative lower bound on redundant requests. If every active
    # operand agrees at every position, no grammar information is needed.
    return ((x!=4)&(x!=x[:,0:1])).any((1,2))[:,None].expand(-1,3)
def test_paired(net,dest):
    cases=readz(DATA/'paired.gz')
    values=torch.full((len(cases),6,6),4,dtype=torch.long)
    m=torch.zeros((len(cases),3),dtype=torch.long)
    for j,c in enumerate(cases):
        values[j,:c['n']]=torch.tensor([int(v)for v in c['values']])[:,None]
        for q,a in c['turns']:m[j,int(q)-7]=ABC.index(a)+1
    y=torch.tensor([[int(t)for t in c['target']]for c in cases])
    assert torch.equal(programmed(values,m),y)
    assert (values[::2]==values[1::2]).all() and (y[::2]!=y[1::2]).all()
    alt=m.view(-1,2,3).flip(1).reshape(-1,3)
    out,turns,bad,act,seen=play(net,'grammar',values,m)
    results=dict(autonomous=out,supplied=net.execute('grammar',values,m),
        blind=net.execute('grammar',values,torch.zeros_like(m)),
        swapped=net.execute('grammar',values,alt),programmed=programmed(values,m))
    totals={}
    for key,v in results.items():
        good=(v==y).all(1)
        totals[key]=dict(correct=logsum(good),pairs=logsum(good.view(-1,2).all(1)),digits=logsum(v==y))
    totals.update(exchanges=logsum(turns),invalid=logsum(bad),full_questions=logsum(((m==seen).all(1))&~bad))
    detail=[]
    for i,case in enumerate(cases):
        detail.append(dict(index=i,turns=transcript('grammar',act[i].tolist(),m[i]),decisions=act[i].tolist(),
            target=case['target'],**{k:code(v[i].tolist())if int(v[i,0])>=0 else None for k,v in results.items()}))
    writez(dest/'paired-results.gz',detail)
    return totals
def independent(net,dest):
    scores=[]
    for mode in ['grammar','word']:
        for style in ['mixed','constant','contrast']:
            if mode=='word'and style=='contrast':continue
            n=8192;x,r,y=supply(mode,n,'test')
            if mode=='grammar':
                # Masked values vary independently at each position in the contrast control.
                if style=='constant':
                    x=torch.where(x==4,x,x[:,0:1])
                if style=='contrast':
                    x=torch.where(x==4,x,torch.randint(4,x.shape))
                y=programmed(x,r)
            elif style=='constant':
                x=x[:,0:1].expand(-1,6)
                y=y[:,0:1].expand(-1,6)
            got,t,bad,a,seen=play(net,mode,x,r)
            ok=(got==y).all(1)
            full=net.execute(mode,x,r)
            blank=net.execute(mode,x,torch.zeros_like(r))
            unused=logsum((seen!=0)&~coverage(x,mode))
            scores.append(dict(mode=mode,style=style,n=n,correct=logsum(ok),digits=logsum(got==y),invalid=logsum(bad),
                  requests=logsum(t),hist=sortedkeys(Counter(t.tolist())),unused=unused,
                  no_question=logsum((t==0)&ok),supplied=logsum((full==y).all(1)),
                  blind=logsum((blank==y).all(1)),baseline=logsum(r!=0)))
    return scores
def arrange(k,g):
    # Generator finds the old semantic patterns and emits a historical command.
    # Only the environment gets to use the speaker's private word and route lookup.
    raw=np.load(DATA/f'test{k}.npz')
    p=raw['p'];s=raw['s']
    policies=readz(DATA/f'line{k}.gz')
    pol=policies[g];lex=np.asarray(pol['lex'])
    inv=np.zeros(len(lex),int);inv[lex[OPS]]=OPS
    selectors={};surface={};commands=[]
    for r,(key,pos,t)in pol['routes'].items():
        surface[key]=(pos,t);selectors[len(pos),t]=list(map(int,r))
    for block in np.split(p,9):
        key=code([list(dict.fromkeys(block[0])).index(w)+1 for w in block[0]])
        pos,t=surface[key]
        buf=np.zeros_like(block);buf[:,:len(pos)]=lex[block[:,pos]]
        if t:buf[:,len(pos)]=t
        commands.append(buf)
    cmd=np.vstack(commands)
    if g==6:assert np.array_equal(cmd,raw['x'])
    mask=np.isin(cmd,OPS)
    n=mask.sum(1)
    # Parse the actual message before answering requests.
    routes=np.stack([selectors[int(v),int(row[v])if v<6 else 0]for row,v in zip(cmd,n)])
    tab=TABLE[inv[cmd]]
    assert np.array_equal(tab[np.arange(len(p))[:,None],routes],TABLE[p])
    return p,s,cmd,mask,tab,routes
def trace_word(a,m):return transcript('word',a.tolist(),m.tolist())
def history(net,k,g,dest,trace=False):
    p,s,cmd,mask,tab,routes=arrange(k,g)
    # 16 independent starts for each of 756 commands.
    y=torch.tensor(TABLE[p[None],s].reshape(-1,6))
    rr=planes(torch.tensor(routes)).repeat(len(s),1)
    use=torch.tensor(mask).repeat(len(s),1)
    state=torch.tensor(s.reshape(-1,6)).long()
    ix,jx=torch.where(use)
    all_words=torch.tensor(tab).repeat(len(s),1,1)[ix,jx]
    start=state[ix]
    replies=pairs(all_words)
    # Limit live memory. Each focus starts with an empty transcript.
    results=[]
    for z,rep in zip(start.split(4096),replies.split(4096)):
        results.append(play(net,'word',z,rep))
    pred,wturns,wbad,wact,wseen=[torch.cat(v)for v in zip(*results)]
    badw=torch.zeros(len(y),dtype=torch.long).index_add_(0,ix,wbad.long())>0
    vals=torch.full((len(y),6,6),4,dtype=torch.long)
    vals[ix,jx]=pred.clamp_min(0)
    correct_values=all_words.gather(1,start)
    wordok=logsum((correct_values==pred).all(1))
    # Baseline decodes full replies with conventional pair arithmetic.
    vref=torch.full_like(vals,4)
    refwords=torch.stack(((replies-1)//4,(replies-1)%4),2).reshape(-1,4)
    vref[ix,jx]=refwords.gather(1,start)
    assert torch.equal(programmed(vref,rr),y)
    result,qturns,qbad,qact,qseen=play(net,'grammar',vals,rr)
    bad=badw|qbad
    result[bad]=-1
    correct=(result==y).all(1)
    turns=torch.zeros_like(qturns).index_add_(0,ix,wturns)+qturns
    target_words=coverage(start,'word')
    extra=logsum((wseen!=0)&~target_words)+logsum((qseen!=0)&~coverage(vref,'grammar'))
    stats=dict(line=k,generation=g,n=len(y),correct=logsum(correct),digits=logsum(result==y),invalid=logsum(bad),
            words=len(ix),words_correct=wordok,word_turns=logsum(wturns),grammar_turns=logsum(qturns),
            total=logsum(turns),baseline=logsum(replies!=0)+logsum(rr!=0),unused_lower=extra,
            exact16=logsum(correct.view(16,-1).all(0)))
    if trace:
        # Decisions encode every question and stop. Recompute replies from the supplied environment.
        np.savez_compressed(dest/f'{k}-{g}.npz',out=result.numpy().astype('i1'),w=wact.numpy().astype('i1'),
              q=qact.numpy().astype('i1'),turns=turns.numpy().astype('i1'))
    return stats
@torch.inference_mode()
def score(root,seed,kind):
    dest=root/str(seed)/kind
    dest.mkdir(exist_ok=True,parents=True)
    model=agent_from(dest.parent,kind)
    first=frozen(model)
    torch.manual_seed(240491)
    started=time.process_time()
    trials=test_paired(model,dest)
    simple=independent(model,dest)
    rows=[]
    for g in (range(7)if kind=='base'else [6]):
        for k in range(1800,1808):
            rows.append(history(model,k,g,dest,kind=='base' and (seed==2401 or g==6)))
        print(seed,kind,'gen',g,'exact',sum(r['correct']for r in rows[-8:]),'of',sum(r['n']for r in rows[-8:]),flush=True)
    snaps=frozen(model)
    assert all(np.array_equal(v,snaps[k])for k,v in first.items())
    savecsv(dest/'historical.csv',rows)
    dump(dest/'metrics.json',dict(paired=trials,tests=simple,cpu_s=time.process_time()-started))
    print(seed,kind,trials,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',nargs='?',type=Path,default=Path('runs'))
    p.add_argument('--seed',type=int,choices=SEEDS)
    p.add_argument('--policy',choices=PRICES)
    a=p.parse_args()
    for s in ([a.seed]if a.seed else SEEDS):
        for k in ([a.policy] if a.policy else PRICES):score(a.root,s,k)
