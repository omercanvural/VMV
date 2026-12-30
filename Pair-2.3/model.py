"""Shared vocabulary, softmax and Adam used by archived and new VMV readers."""
import os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[var]='1'
import numpy as np
from pathlib import Path
VOCAB='0123seicmpnklxybrqdwghAjBatzuovfE'
V=len(VOCAB)
assert V==33==len(set(VOCAB))
def softmax(a):
    exp=np.exp(a-a.max(-1,keepdims=True))
    return exp/exp.sum(-1,keepdims=True)
class Adam:
    def __init__(self,params):
        self.params=params
        self.m={k:0 for k in params}
        self.v={k:0 for k in params}
        self.t=0
    def update(self,g,lr):
        self.t+=1
        size=sum(float((a*a).sum())for a in g.values())**.5
        scale=1/max(1.,size)
        for k,w in self.params.items():
            u=g[k]*scale
            self.m[k]=m=.9*self.m[k]+.1*u
            self.v[k]=v=.99*self.v[k]+.01*u*u
            w-=lr*(m/(1-.9**self.t))/(np.sqrt(v/(1-.99**self.t))+1e-8)
