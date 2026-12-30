"""VMV 2.5 channel and reusable embeddings. The public channel only splits spellings."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
UP = HERE / 'upstream'
sys.path.insert(0, str(UP))
import torch
from torch import nn
import game
from learner import Agent
from run import SEEDS
ROOTS='abcdehiklmnoprst'
def word(a,b):
    return ROOTS[a-1]+ROOTS[b-1]
def spell(mask):
    assert 0 < mask < 63
    return ROOTS[mask//8]+ROOTS[mask%8]
# The speaker puts a two-letter token on the channel. The environment exposes its
# characters in order. Index zero denotes an unanswered question.
LETTERS=torch.tensor([[0,0]]+[[ROOTS.index(x)+1 for x in spell(i)]for i in range(1,63)])
class Reusable(nn.Module):
    def __init__(self,policy):
        super().__init__()
        self.letters=nn.Embedding(9,3,padding_idx=0)
        self.policy=policy
    def forward(self,m):
        h=self.letters(LETTERS[m])
        return h.mean(-2) if self.policy else h.flatten(-2)
class Reader(Agent):
    def __init__(self):
        super().__init__()
        with torch.random.fork_rng():
            self.body['grammar'].reply=Reusable(False)
            self.policy['grammar'].ev=Reusable(True)

def load(root,seed,variant='new'):
    if variant=='old':
        path=UP/'old'/str(seed)/'base.pt'
        net=Agent()
    else:
        path=Path(root)/str(seed)/'base.pt'
        net=Reader()
    net.load_state_dict(torch.load(path,map_location='cpu',weights_only=True))
    return net.eval()
