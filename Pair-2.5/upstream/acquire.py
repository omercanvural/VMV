"""Train the output networks with sampled correctness feedback. No route or digit targets enter the loss."""
from game import *
from learner import Agent
import argparse,time,os
torch.set_num_threads(1)
def feedback(logits,goal):
    # Simulate six yes/no judgments on the chosen digits.
    p=logits.softmax(-1)
    with torch.no_grad():
        sampled=torch.multinomial(p.flatten(0,1),1).reshape(goal.shape)
        ok=(sampled==goal).float()
    confidence=p.gather(2,sampled[:,:,None]).squeeze(-1)
    return torch.nn.functional.binary_cross_entropy(confidence,ok)
def train(root,seed,steps,batch):
    torch.manual_seed(seed)
    root.mkdir(parents=True,exist_ok=True)
    net=Agent();curves=[]
    print('Weights',sum(p.numel() for p in net.parameters()),flush=True)
    for mode in ('grammar','word'):
        opt=torch.optim.AdamW(net.body[mode].parameters(),lr=.008,weight_decay=.001)
        start=time.process_time()
        for i in range(1,steps+1):
            x,v,y=supply(mode,batch)
            # Exploration presents complete and randomly occluded replies.
            m=v.masked_fill((torch.rand(v.shape)<.45)&(torch.rand((batch,1))<.20),0)
            logits=net.body[mode](x,m)
            loss=feedback(logits,y)
            opt.zero_grad();loss.backward()
            torch.nn.utils.clip_grad_norm_(net.body[mode].parameters(),2)
            opt.step()
            if i in (1,25,50,100,200,400,800,1200,1600,2400)or i==steps:
                with torch.no_grad(),torch.random.fork_rng():
                    torch.manual_seed(400004)
                    x,v,y=supply(mode,2048,'dev')
                    ok=net.execute(mode,x,v)==y
                    row=dict(mode=mode,step=i,examples=i*batch,digit=float(ok.float().mean()),
                           exact=float(ok.all(1).float().mean()),cpu_seconds=round(time.process_time()-start,4))
                    curves.append(row)
                    print(mode,i,round(row['digit'],4),round(row['exact'],4),row['cpu_seconds'],flush=True)
    dump(root/'acquire.json',curves)
    torch.save(net.state_dict(),root/'acquired.pt')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path);a.add_argument('seed',type=int)
    a.add_argument('--steps',type=int,default=1600);a.add_argument('--batch',type=int,default=192)
    train(**vars(a.parse_args()))
