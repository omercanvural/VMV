"""The environment steps on the learned action. No correction, automatic stop, retry or legality mask."""
from game import *

@torch.inference_mode()
def play(agent,mode,x,replies,detail=False):
    b,k=replies.shape
    m=torch.zeros_like(replies)
    live=torch.ones(b,dtype=torch.bool);invalid=~live
    actions=torch.full((b,k+1),-1,dtype=torch.long)
    charge=torch.zeros(b,dtype=torch.long)
    for j in range(k+1):
        if not live.any():break
        a=agent.choose(mode,x,m)
        actions[live,j]=a[live]
        request=live&(a!=0)
        rows=torch.where(request)[0]
        cols=a[rows]-1
        bad=(m[rows,cols]!=0)|(replies[rows,cols]==0)
        invalid[rows[bad]]=True
        m[rows,cols]=replies[rows,cols]
        charge+=request
        live=request&~invalid
    assert not live.any()
    pred=agent.execute(mode,x,m)
    pred[invalid]=-1
    return pred,charge,invalid,actions,m
def transcript(mode,acts,replies):
    letters='789' if mode=='grammar' else 'LR'
    out=[];seen=set()
    for a in acts:
        if a<=0:break
        v=int(replies[a-1])
        out.append(letters[a-1]+(ABC[v-1] if v and a not in seen else '!'))
        seen.add(a)
    return out
