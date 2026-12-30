"""Matched historical, command-pair and held-out tests. Each run is cold."""
from encoding25 import *
from evaluate import (TABLE,arrange,savecsv,logsum,SYMBOLS,play,programmed)
from challenge import tasks,unseen
import argparse,csv,numpy as np

TOKEN=game.read(HERE/'data25/tokens.json')['ids']
COST=torch.tensor([[len(t) for t in TOKEN[c]]for c in SYMBOLS]);COST[0]=0
def history(k,g):
    p,s,cmd,mask,tab,r=arrange(k,g)
    count=len(s)
    routes=torch.tensor(r).repeat(count,1)
    tables=torch.tensor(np.where(mask[:,:6,None],tab[:,:6],-1)).repeat(count,1,1)
    overhead=COST[torch.tensor(cmd)].sum(1).repeat(count,1)
    short=overhead-(COST[torch.tensor(cmd[:,:6])]*torch.tensor(mask[:,:6,None])).sum(1).repeat(count,1)
    short+=torch.tensor(mask.sum(1)).repeat(count)[:,None]
    truth=torch.tensor(TABLE[p[None],s].reshape(-1,6))
    return (routes,tables,torch.tensor(s.reshape(-1,6)).long()),(overhead,short),truth
def targets(route,tables,start):
    return tables.gather(1,route[:,:,None].expand(-1,-1,4)).gather(2,start[:,:,None]).squeeze(-1)
def spelling(replies):
    # Form the two letters and recover their individual IDs via a character tokenizer.
    names=[[word(i,j)for j in range(1,17)]for i in range(1,17)]
    ids=torch.tensor([[[ROOTS.index(c)+1 for c in name]for name in row]for row in names])
    return ids[replies[:,0]-1,replies[:,1]-1]
@torch.inference_mode()
def evaluate(nets,data,costs=None,expected=None):
    r,tab,s=data
    y=targets(r,tab,s)
    if expected is not None:assert torch.equal(y,expected)
    iw,slot=torch.where(tab[:,:,0]>=0)
    t=tab[iw,slot];w=game.pairs(t);initial=s[iw]
    true=t.gather(1,initial)
    net=nets['new']
    chunks=[play(net,'word',z,m)for z,m in zip(initial.split(4096),w.split(4096))]
    decoded,turns,wrong,wa,_=[torch.cat(a)for a in zip(*chunks)]
    full=spelling(w)
    assert torch.equal(w,full)
    inline=torch.cat([net.execute('word',z,m)for z,m in zip(initial.split(4096),full.split(4096))])
    # No assuming a successful word decode. Check every predicted value before sharing the grammar run.
    same=torch.equal(decoded,inline) and not wrong.any()
    rcount=torch.zeros(len(r),dtype=torch.long).index_add_(0,iw,turns)
    per=torch.bincount(iw,minlength=len(r))
    wrbad=torch.zeros(len(r),dtype=torch.long).index_add_(0,iw,wrong.long())>0
    ans=game.planes(r);cold=torch.isin(ans,torch.tensor(unseen())).any(1)
    records=[];save=dict(target=y,word_actions=wa,word_count=rcount)
    for mode,model in [('original',nets['old']),('split',net),('named',net)]:
        complete=mode=='named'
        wp=inline if complete else decoded
        if not (complete and same):
            vals=torch.full((len(r),6,6),4,dtype=torch.long)
            vals[iw,slot]=wp.clamp_min(0)
            out,qt,err,qa,m=play(model,'grammar',vals,ans)
            supplied=model.execute('grammar',vals,ans)
        bad=err if complete else (err|wrbad)
        got=out.masked_fill(bad[:,None],-1)
        correct=(got==y).all(1)
        words=0 if complete else logsum(rcount)
        ex=words+logsum(qt)
        total=dict(line='',generation='',method=mode,n=len(y),correct=logsum(correct),invalid=logsum(bad),
                  all_grammar=logsum((supplied==y).all(1)),cold=logsum(cold),cold_ok=logsum(correct&cold),
                  words=len(iw),words_ok=logsum((wp==true).all(1)),word_queries=words,grammar_queries=logsum(qt),
                  exchanges=ex,question_tokens=2*ex)
        if costs is not None:
            cmd=costs[int(complete)]
            total.update(command_o=logsum(cmd[:,0]),command_q=logsum(cmd[:,1]),
                         wire_o=logsum(cmd[:,0])+2*ex,wire_q=logsum(cmd[:,1])+2*ex)
        records.append(total)
        save[mode+'_pred']=got;save[mode+'_actions']=qa
    return records,{k:v.numpy().astype('i1')for k,v in save.items()}
@torch.inference_mode()
def pairs(nets):
    cases=game.readz(UP/'data/paired.gz')
    x=torch.full((144,6,6),4,dtype=torch.long)
    m=torch.zeros((144,3),dtype=torch.long)
    for j,c in enumerate(cases):
        x[j,:c['n']]=torch.tensor([int(t)for t in c['values']])[:,None]
        for q,v in c['turns']:m[j,int(q)-7]=game.ABC.index(v)+1
    y=torch.tensor([list(map(int,c['target']))for c in cases])
    assert torch.equal(programmed(x,m),y)
    swap=m.view(-1,2,3).flip(1).reshape(-1,3)
    rec=[]
    for kind,net in nets.items():
        pred,t,bad,acts,received=play(net,'grammar',x,m)
        for i,c in enumerate(cases):
            tr=[];seen=set()
            for a in acts[i].tolist():
                if a<=0:break
                v=int(m[i,a-1]);ans='!' if not v or a in seen else spell(v) if kind=='new' else game.ABC[v-1]
                tr.append(str(a+6)+ans);seen.add(a)
            rec.append(dict(case=i,kind=kind,values=c['values'],target=c['target'],dialogue=' '.join(tr),
                full=bool(torch.equal(received[i],m[i])and not bad[i]),invalid=bool(bad[i]),
                prediction=game.code(pred[i].tolist())if not bad[i]else '!',exchanges=int(t[i])))
        for key,v in [('supplied',m),('swapped',swap),('blank',torch.zeros_like(m))]:
            for row,z in zip(rec[-len(cases):],net.execute('grammar',x,v)):row[key]=game.code(z.tolist())
    return rec
def evaluate_seed(root,seed,check=False):
    dest=root/str(seed)
    nets={kind:load(root,seed,kind)for kind in ['old','new']}
    for branch in ['body','policy']:
        for k,v in getattr(nets['old'],branch)['word'].state_dict().items():
            assert torch.equal(v,getattr(nets['new'],branch)['word'].state_dict()[k])
    def writecsv(name,rows):
        if check:
            with (dest/name).open() as f:assert list(csv.DictReader(f))==[{k:str(v)for k,v in a.items()}for a in rows]
        else:savecsv(dest/name,rows)
    def predictions(name,arr):
        if check:
            with np.load(dest/name)as z:
                for key in arr:assert np.array_equal(z[key],arr[key])
        else:np.savez_compressed(dest/name,**arr)
    writecsv('paired.csv',pairs(nets))
    records,arr=evaluate(nets,tasks())
    writecsv('novel.csv',records);predictions('novel.npz',arr)
    print(seed,[(a['method'],a['correct'],a['cold_ok'],a['exchanges']) for a in records],flush=True)
    rows=[]
    for g in range(7):
        for k in range(1800,1808):
            results,arr=evaluate(nets,*history(k,g))
            rows.extend([dict(z,line=k,generation=g)for z in results])
            if seed==2401 or g==6:predictions(f'{k}-{g}.npz',arr)
        print(seed,'generation',g,[sum(a['correct'] for a in rows[-24+i::3])for i in range(3)],flush=True)
    writecsv('historical.csv',rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--seed',type=int,choices=SEEDS)
    p.add_argument('--check',action='store_true');a=p.parse_args()
    for s in ([a.seed] if a.seed else SEEDS):evaluate_seed(a.root,s,a.check)
