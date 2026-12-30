"""Trainable receiver. No imports from the simulator, no response arithmetic or action ordering."""
import torch
from torch import nn
import torch.nn.functional as F
class Residual(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.ff=nn.Sequential(nn.LayerNorm(d),nn.Linear(d,d*2),nn.GELU(),nn.Linear(d*2,d))
    def forward(self,x):return x+self.ff(x)
class Router(nn.Module):
    """One cross-attention block. Raw character IDs are embedded at six learned positions."""
    def __init__(self,d=16):
        super().__init__()
        self.reply=nn.Embedding(63,6,padding_idx=0)
        self.query=nn.Linear(3,d)
        self.key=nn.Parameter(torch.randn(6,d)*.45)
        self.ff=Residual(d)
        self.symbol=nn.Embedding(5,d,padding_idx=4)
        self.post=Residual(d)
        self.out=nn.Linear(d,4)
    def forward(self,x,m):
        # Each input word is represented by its predicted effects at all six starting digits.
        # Shorter masks align at the right edge. Width six takes the full original tensor.
        width=x.size(-1)
        if not 1 <= width <= 6:
            raise ValueError("expected 1–6 output positions")
        q=self.ff(self.query(self.reply(m)[:,:,-width:].transpose(1,2)))
        att=(q@self.key.T)/(q.shape[-1]**.5)
        att=att.masked_fill(x[:,:,0,None].transpose(1,2)==4,-1e4).softmax(-1)
        y=(att.unsqueeze(-1)*self.symbol(x.transpose(1,2))).sum(2)
        return self.out(self.post(y))
class Word(nn.Module):
    def __init__(self,d=32):
        super().__init__()
        self.reply=nn.Embedding(17,8,padding_idx=0)
        self.state=nn.Embedding(4,8)
        self.inp=nn.Linear(24,d)
        self.ff=Residual(d)
        self.out=nn.Linear(d,4)
    def forward(self,x,m):
        a=self.reply(m).flatten(1)[:,None].expand(-1,x.size(1),-1)
        h=self.inp(torch.cat([self.state(x),a],-1))
        return self.out(self.ff(h))
class Decision(nn.Module):
    """A learned value for stop and each request, with no action mask."""
    def __init__(self,k,d=32):
        super().__init__()
        self.k=k
        self.count=nn.Embedding(7,8)
        self.ev=nn.Embedding(63 if k==3 else 17,3,padding_idx=0)
        self.col=nn.Sequential(nn.Linear(4,16),nn.GELU(),nn.Linear(16,12),nn.GELU())
        self.states=nn.Linear(20+k*4,d)
        self.ff=Residual(d)
        self.out=nn.Linear(d,k+1)
    def forward(self,x,m):
        if self.k==3:
            n=(x[:,:,0]!=4).long().sum(1)
            vec=F.one_hot(x,5)[...,:4].float().sum(1)/n[:,None,None]
        else:
            n=m.new_zeros(len(x))
            vec=F.one_hot(x,4).float()
        z=torch.cat([self.col(vec).mean(1),self.count(n),(m!=0).float(),self.ev(m).flatten(1)],1)
        return self.out(self.ff(self.states(z)))
class Agent(nn.Module):
    def __init__(self):
        super().__init__()
        self.body=nn.ModuleDict({'grammar':Router(),'word':Word()})
        self.policy=nn.ModuleDict({'grammar':Decision(3),'word':Decision(2)})
    def execute(self,mode,x,m):return self.body[mode](x,m).argmax(-1)
    def choose(self,mode,x,m):return self.policy[mode](x,m).argmax(1)
