"""Fit action values from observed rewards. No next-question labels or ordered demonstrations."""
from game import *
from learner import Agent
from dialogue import play
import argparse,time,copy
torch.set_num_threads(1)
def state_batch(mode,batch,agent):
    x,reply,y=supply(mode,batch)
    n,k=reply.shape
    # Explore uniformly over partial transcripts. Inputs are sets of received answers.
    m=reply.masked_fill(torch.rand(reply.shape)<.5,0)
    with torch.no_grad():
        exact=(agent.execute(mode,x,m)==y).all(1).float()
    return x,reply,m,exact
def step_targets(x,reply,m,exact,teacher,penalty):
    b,k=m.shape
    # Simulate the immediate transition of every possible request including illegal ones.
    cols=torch.eye(k,dtype=torch.bool)[None]
    nxt=torch.where(cols,reply[:,None],m[:,None]).reshape(-1,k)
    with torch.no_grad():
        possible=(m==0)&(reply!=0)
        v=teacher(torch.repeat_interleave(x,k,0),nxt).amax(1).view(b,k).clamp(0,1)
        # Duplicate or invalid requests terminate without an execution reward.
        returns=possible.float()*v-penalty
        return torch.cat([exact[:,None],returns],1)
def agent_from(root,which='acquired'):
    agent=Agent()
    agent.load_state_dict(torch.load(root/(which+'.pt'),map_location='cpu',weights_only=True))
    return agent.eval()
def train(root,seed,cost,name,steps,batch):
    agent=agent_from(root)
    torch.manual_seed(seed+400)
    logs=[]
    for mode in ('grammar','word'):
        dec=agent.policy[mode].train()
        target=copy.deepcopy(dec).eval()
        opt=torch.optim.AdamW(dec.parameters(),lr=.004,weight_decay=.001)
        start=time.process_time()
        for i in range(1,steps+1):
            if i%20==1:target.load_state_dict(dec.state_dict())
            x,r,m,stop=state_batch(mode,batch,agent)
            val=step_targets(x,r,m,stop,target,cost)
            pred=dec(x,m)
            loss=(pred-val).square().mean()
            opt.zero_grad();loss.backward()
            torch.nn.utils.clip_grad_norm_(dec.parameters(),1)
            opt.step()
            if i in (1,25,50,100,200,400,800,1200,1600,2400)or i==steps:
                with torch.random.fork_rng(),torch.no_grad():
                    torch.manual_seed(510004)
                    x,r,y=supply(mode,2048,'dev')
                    out,turns,bad,_,_=play(agent,mode,x,r)
                    ok=(out==y).all(1)
                    rec=dict(step=i,mode=mode,examples=i*batch,exact=float(ok.float().mean()),
                        exchanges=float(turns.float().mean()),invalid=int(bad.sum()),reward=float((ok.float()-cost*turns).mean()),cpu_seconds=round(time.process_time()-start,4))
                    logs.append(rec)
                    print(mode,i,round(rec['exact'],4),round(rec['exchanges'],4),int(bad.sum()),rec['cpu_seconds'],flush=True)
    dump(root/(name+'.json'),dict(seed=seed,penalty=cost,train=logs))
    torch.save(agent.state_dict(),root/(name+'.pt'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path);p.add_argument('seed',type=int)
    p.add_argument('--cost',type=float,default=.04);p.add_argument('--name',default='base')
    p.add_argument('--steps',type=int,default=1200);p.add_argument('--batch',type=int,default=192)
    train(**vars(p.parse_args()))
