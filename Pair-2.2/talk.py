"""Public turn-taking rules. No task generator, lexicon, model weights or decoder imports."""
import numpy as np
import json,re
from pathlib import Path
ABC=json.loads(Path(__file__).with_name('alphabet.json').read_text())
SYMS={w:i for i,w in enumerate(ABC)}
OPS=np.array(list(range(4,25))+list(range(33,len(ABC))),dtype=np.int32)
def digits(x):return ''.join(str(int(v))for v in x)
def spell(x):return ''.join(ABC[j] for j in x if j)
def frame(text,focus,code):
    pieces=re.findall(r'[a-zA-Z]|[0-9]{3}',text)
    if ''.join(pieces)!=text or pieces.count(focus)!=1 or not 2<=len(pieces)<=6:raise ValueError('One focus per command required')
    v=np.zeros(6,dtype='i')
    v[:len(pieces)]=[code if w==focus else SYMS[w]for w in pieces]
    return v
def parse(q):
    if re.fullmatch('[0-3]6',q):return [i for i in range(4)if i!=int(q[0])],None
    if re.fullmatch('[0-3]{1,2}4',q)and (len(q)==2 or q[0]!=q[1]):
        return [int(k)for k in q[:-1]],None
    if re.fullmatch('[0-3][01]5',q):return [int(q[0])],int(q[1])
    raise ValueError('Bad question')
def reduce_answer(vals,bit):
    return vals if bit is None else (vals>>bit)&1
class Speaker:
    """A closure gives only replies. Questions test the active word in an isolated lane."""
    def __init__(self,predict,word):
        self.predict=predict;self.word=int(word)
    def reply(self,q):
        states,bit=parse(q)
        x=np.full((1,6),self.word,dtype='i')
        s=np.zeros_like(x);s[0,:len(states)]=states
        return digits(reduce_answer(self.predict(x,s)[0,:len(states)],bit))

class Listener:
    """One temporary candidate set. Use only raw prediction calls, then forget the binding."""
    def __init__(self,predict):
        self.predict=predict
        self.pool=OPS.copy()
        self.rounds=[];self.seen=set();self.tested=0;self.batches=0;self.first=256
        self.bits=set()
    def _test(self,x,s):
        self.tested+=len(x);self.batches+=1
        return self.predict(x,s)
    def watch(self,focus,text,start,answer):
        if self.rounds:raise ValueError('Example must come first')
        if not re.fullmatch('[0-3]{6}',start)or not re.fullmatch('[0-3]{6}',answer):raise ValueError('Expected six states')
        v=frame(text,focus,-1)
        # Put the possible familiar spellings into the context and observe which lanes vary.
        self.pool=OPS[~np.isin(OPS,v)]
        x=np.tile(v,(len(self.pool),1));x[:,v==-1]=self.pool[:,None]
        s=np.tile(list(map(int,start)),(len(x),1))
        got=self._test(x,s)
        self.pool=self.pool[(got==list(map(int,answer))).all(1)]
        for i in np.flatnonzero(np.ptp(got,axis=0)):self.seen.add(int(start[i]))
        self.first=len(self.pool)
    def ask(self,kind='pair',rng=None):
        if len(self.pool)<=1:return None
        unseen=[i for i in range(4)if i not in self.seen]
        if kind=='random':
            a,b=rng.choice(4,2,replace=False)
            return f'{a}{b}4'
        if kind=='bit':
            for i in unseen:
                for j in (0,1):
                    if (i,j)not in self.bits:return f'{i}{j}5'
            return None
        if kind=='wide':
            if len(unseen)>=3:
                skip=next(i for i in range(4)if i not in unseen[:3])
                return f'{skip}6'
            kind='pair'
        if kind not in ('single','pair'):raise ValueError('Unknown question type')
        if not unseen:return None
        return digits(unseen[:2 if kind=='pair'else 1])+'4'
    def hear(self,q,reply):
        inputs,b=parse(q)
        if len(reply)!=len(inputs)or set(reply)-set('0123'if b is None else'01'):raise ValueError('Unexpected reply')
        x=np.repeat(self.pool[:,None],6,axis=1)
        s=np.zeros_like(x);s[:,:len(inputs)]=inputs
        got=reduce_answer(self._test(x,s)[:,:len(inputs)],b)
        self.pool=self.pool[(got==list(map(int,reply))).all(1)]
        if b is None:self.seen.update(inputs)
        else:
            i=inputs[0];self.bits.add((i,b))
            if (i,1-b)in self.bits:self.seen.add(i)
        self.rounds.append((q,reply,len(self.pool)))
    @property
    def binding(self):return int(self.pool[0])if len(self.pool)==1 else None
    def use(self,focus,message,state):
        if self.binding is None:raise ValueError('Word unresolved')
        if not re.fullmatch('[0-3]{6}',state):raise ValueError('Expected six digits')
        return digits(self.predict(frame(message,focus,self.binding)[None],np.array([list(map(int,state))]))[0])
def clarify(predict,reply,kind='pair',context=None,rng=None,limit=8):
    a=Listener(predict)
    if context is not None:a.watch(*context)
    while len(a.rounds)<limit:
        q=a.ask(kind,rng)
        if q is None:break
        a.hear(q,reply(q))
    return a

def immediate(head,focus,message,state,reply):
    """Execute one pending command only if all surviving spellings agree on the answer."""
    a=Listener(head.predict);a.pool=head.pool.copy()
    v=frame(message,focus,-1)
    a.pool=a.pool[~np.isin(a.pool,v)]
    while len(a.pool):
        x=np.tile(v,(len(a.pool),1));x[:,v==-1]=a.pool[:,None]
        s=np.tile(list(map(int,state)),(len(x),1))
        y=a._test(x,s)
        uncertain=np.flatnonzero(np.ptp(y,axis=0))
        if not len(uncertain):return digits(y[0]),a
        targets=sorted(set(int(state[i])for i in uncertain)-a.seen)
        if not targets:break
        if len(targets)>=3:q=str(next(i for i in range(4)if i not in targets[:3]))+'6'
        else:q=digits(targets)+'4'
        a.hear(q,reply(q))
    return None,a
