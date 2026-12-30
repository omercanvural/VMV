"""A small, iterative VMV reader. Inference uses the measured local network outputs."""
from array import array
from pathlib import Path
import json,argparse

ROOTS='abcdehiklmnoprst'
DOM={a:i for i,a in enumerate(ROOTS)if i}
RUNS=Path(__file__).resolve().parent/'runs'
TRIPLES=[(x,y,z) for x in range(4) for y in range(4) for z in range(4)]
VARS={s:bytes(r[j] for r in TRIPLES) for j,s in enumerate('XYZ')}
SETS=[tuple(i for i in range(4)if m&(1<<i)) for m in range(16)]
DIAG=[sum(1<<(i*5)for i in a)for a in SETS]
def domain(text):
    if text not in DOM:raise ValueError('A support must be one nonempty root')
    return DOM[text]
def bits(digits):
    mask=0
    for x in digits:mask|=1<<x
    if not 0<mask<16:raise ValueError('Expected nonempty digits from 0 to 3')
    return mask
def union(r):return (r|r>>4|r>>8|r>>12)&15
def lift(v):
    # All sixteen subsets of four input digits. Empty subsets are internal only.
    a,b,c,d=v
    return (0,a,b,a|b,c,a|c,b|c,a|b|c,d,a|d,b|d,a|b|d,c|d,a|c|d,b|c|d,a|b|c|d)
def apply(t,r):
    return t[r&15]|(t[r>>4&15]<<4)|(t[r>>8&15]<<8)|(t[r>>12]<<12)
def decode(seq):
    if len(seq)%2:raise ValueError('Incomplete frame')
    for i in range(0,len(seq),2):
        op=seq[i]
        if op not in 'abc':raise ValueError('Invalid frame at '+str(i//2))
        yield op,domain(seq[i+1])
def split(wire):
    if wire.count('0')!=1:raise ValueError('Expected one program delimiter')
    expr,payload=wire.split('0')
    if len(payload)<3:raise ValueError('Missing initial set or frame')
    return expr,domain(payload[0]),payload[1:]
def parse(expr):
    i=0
    while i<len(expr):
        c=expr[i];i+=1
        if c in 'XYZC':yield c
        elif c in ROOTS and i<len(expr) and expr[i]in ROOTS:
            yield c+expr[i];i+=1
        else:raise ValueError('Invalid expression at '+str(i-1))
class Kernel:
    def __init__(self,seed=2601,root=RUNS,control=False):
        info=json.loads((Path(root)/f'{seed}.json').read_text())
        if info['roots']!=ROOTS:raise ValueError('Wrong channel')
        self.words={a+b:bytes(info['word'][16*i+j])+bytes(range(4,256))
                    for i,a in enumerate(ROOTS)for j,b in enumerate(ROOTS)}
        self.branch=bytes(info['control' if control else 'branch'])
    def compile(self,expr):
        stack=[];peak=steps=0;gate=self.branch
        for op in parse(expr):
            steps+=1
            if op in VARS:stack.append(VARS[op])
            elif op=='C':
                if len(stack)<4:raise ValueError('Missing conditional inputs')
                f,t,r,l=stack.pop(),stack.pop(),stack.pop(),stack.pop()
                stack.append(bytes(gate[64*a+16*b+4*u+v] for a,b,u,v in zip(l,r,t,f)))
            else:
                if not stack:raise ValueError('Missing word input')
                stack[-1]=stack[-1].translate(self.words[op])
            peak=max(peak,len(stack))
        if len(stack)!=1:raise ValueError('Expected one expression result')
        return Program(stack[0],steps,peak)
    def run(self,wire):
        expr,start,frames=split(wire)
        return self.compile(expr).run(start,frames)
class Program:
    """The table of a complete expression ranges over X, Y and Z. Only 64 contexts."""
    def __init__(self,table,steps,peak):
        self.table=table;self.steps=steps;self.peak=peak
        self.normal=[];self.ret=[]
        for ys in SETS:
            col=[[bits(table[16*x+4*y+z] for y in ys) if ys else 0 for x in range(4)]for z in range(4)]
            self.normal.append(lift([col[x][x]for x in range(4)]))
            self.ret.append(tuple(lift(v) for v in col))
    def stream(self,start,items,stats=None):
        if not 1<=start<=15:raise ValueError('Invalid initial support')
        # A relation is four rows of four bits. A row groups current digits by saved digit.
        stack=array('H');r=DIAG[start];peak=0;count=0
        for op,m in items:
            if not 1<=m<=15:raise ValueError('Invalid support')
            if op=='b':
                stack.append(r);peak=max(peak,len(stack))
                r=apply(self.normal[m],DIAG[union(r)])
            elif op=='c':
                if not stack:raise ValueError('Unmatched return')
                a,b,c,d=self.ret[m]
                joint=lift((a[r&15],b[r>>4&15],c[r>>8&15],d[r>>12]))
                r=apply(joint,stack.pop())
            elif op=='a':r=apply(self.normal[m],r)
            else:raise ValueError('Unknown mode')
            count+=1
            yield union(r)
        if stack:raise ValueError('Unclosed save')
        if count==0:raise ValueError('Missing frame')
        if stats is not None:
            stats.update(frames=count,depth=peak,saved_payload_bytes=peak*stack.itemsize)
    def run(self,start,frames,stats=None):
        return ''.join(ROOTS[y]for y in self.stream(start,decode(frames),stats))
    def forget(self,start,frames):
        """Marginal sets only. A deliberately lossy memory control."""
        x=start;stack=[];answer=[]
        for op,m in decode(frames):
            if op=='c':
                z=stack.pop();x=bits(self.table[16*i+4*j+k]for i in SETS[x] for j in SETS[m] for k in SETS[z])
            else:
                if op=='b':stack.append(x)
                x=self.normal[m][x]
            answer.append(ROOTS[x])
        return ''.join(answer)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('wire',nargs='?',default='YYttZYC0bacbebbclcl')
    p.add_argument('--seed',type=int,default=2601,choices=[2601,2602,2603]);p.add_argument('--digits',action='store_true')
    args=p.parse_args()
    try:ans=Kernel(args.seed).run(args.wire)
    except ValueError as err:p.error(str(err))
    print(' '.join(''.join(map(str,SETS[domain(c)]))for c in ans)if args.digits else ans)
