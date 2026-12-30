"""Reference semantics using literal digits, distinct complete stacks and no learned tables."""
from itertools import product
import random
ABC='abcdehiklmnoprst'
def support(code):
    return [v for v in range(4) if ABC.index(code)&(1<<v)]
def concrete(code,x,y,z):
    values=[];pos=0
    while pos<len(code):
        op=code[pos]
        if op in ('X','Y','Z'):
            values.append({'X':x,'Y':y,'Z':z}[op])
        elif op=='C':
            lhs,rhs,same,different=values[-4:]
            del values[-4:]
            values.append(same if lhs==rhs else different)
        else:
            inp=values.pop()
            codepoint=ABC.index(code[pos+inp//2])
            values.append(divmod(codepoint,4)[inp%2])
            pos+=1
        pos+=1
    assert len(values)==1
    return values[0]
def ref_table(code):
    return {(x,y,z):concrete(code,x,y,z)for x,y,z in product(range(4),repeat=3)}
def literal(table,init,frames):
    active={(x,())for x in support(init)}
    result='';peak=0
    for i in range(0,len(frames),2):
        op=frames[i];choices=support(frames[i+1])
        nxt=set()
        for x,mem in active:
            if op=='a':z=x;edge=mem
            if op=='b':z=x;edge=mem+(x,)
            if op=='c':z=mem[-1];edge=mem[:-1]
            for y in choices:nxt.add((table[x,y,z],edge))
        active=nxt
        peak=max(peak,len(nxt))
        result+=ABC[sum(2**v for v in {x for x,_ in active})]
    assert all(not mem for _,mem in active)
    return result,peak
def random_expression(rng,branches):
    def build(q):
        if q==0:node=rng.choice('XYZ')
        else:
            parts=[0]*4
            for _ in range(q-1):parts[rng.randrange(4)]+=1
            node=''.join(build(j)for j in parts)+'C'
        if rng.random()<.64:
            # Full range of 256 word functions, including noninvertible ones.
            node+=rng.choice(ABC)+rng.choice(ABC)
        return node
    return build(branches)
def random_frames(rng,n):
    frames=[];depth=0
    for j in range(n):
        if n-j==depth:op='c'
        else:
            actions='aa'+('b'if depth<4 and n-j>depth+1 else '')+('c'if depth else '')
            op=rng.choice(actions)
        frames.append(op+rng.choice(ABC[1:]))
        depth+=int(op=='b')-int(op=='c')
    assert depth==0
    return ''.join(frames)
