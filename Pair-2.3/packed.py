"""Optional routing metadata. Count legal completions without storing a table of forms."""
from math import comb
from exchange import BASE62,infer
import numpy as np

def ways(n,m,k):
    # Complete k slots from n labels, m of which must occur at least once.
    return sum((-1)**i*comb(m,i)*(n-i)**k for i in range(m+1))

def number(n,route):
    used=set();v=0
    for i,d in enumerate(route):
        for a in range(int(d)):
            v+=ways(n,n-len(used|{a}),5-i)
        used.add(int(d))
    if len(route)!=6 or used!=set(range(n)):raise ValueError('Expected a complete route')
    return v

def unpack(n,v):
    if not 0<=v<ways(n,n,6):raise ValueError('Out-of-range rank')
    used=set();out=[]
    for i in range(6):
        for a in range(n):
            count=ways(n,n-len(used|{a}),5-i)
            if v<count:
                used.add(a);out.append(a);break
            v-=count
    return np.array(out)
def transmit(n,reply):
    if n<=4:return infer(n,reply)
    # Compute each bit plane at the speaker. These three probes stay local.
    route,_=infer(n,reply)
    code=number(n,route)
    turns=[['G',BASE62[code//62]],['H',BASE62[code%62]]]
    reconstructed=unpack(n,62*BASE62.index(turns[0][1])+BASE62.index(turns[1][1]))
    return reconstructed,turns
