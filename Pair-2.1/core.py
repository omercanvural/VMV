"""VMV 2.1 portable interpreter. No import of teacher, test generator or semantic tables."""
from pathlib import Path
import json,re
ALPHABET=json.loads(Path(__file__).with_name('alphabet.json').read_text())
WORDS=ALPHABET[4:25]+ALPHABET[33:]
TAGS='0'+''.join(ALPHABET[25:33])
def expand(generators):
    """Enumerate functions once in breadth-first order, removing equivalent recipes."""
    if len(generators)!=3 or any(len(row)!=4 or set(row)-set(range(4))for row in generators):raise ValueError('Invalid primitive')
    programs=[(0,1,2,3)];seen=set(programs);paths=['']
    for i,p in enumerate(programs):
        for op,g in enumerate(generators):
            nxt=tuple(int(g[j])for j in p)
            if nxt not in seen:
                programs.append(nxt);paths.append(paths[i]+str(op));seen.add(nxt)
    return programs,paths
def split(text):
    bits=re.findall('[A-Za-z]|[0-9]{3}',text)
    if ''.join(bits)!=text or not 2<=len(bits)<=6:raise ValueError('Invalid framing')
    return bits
def number(x):
    if not x.isascii()or not x.isdigit():raise ValueError('Expected digits')
    return int(x)
def digits(x,length):
    out=[0]*length
    for i in range(length-1,-1,-1):x,out[i]=divmod(x,6)
    if x:raise ValueError('Route out of range')
    return tuple(out)
def routeid(route):
    n=0
    for x in route:n=n*6+x
    return n
def patterns():
    out=[(0,)]
    for _ in range(5):out=[row+(i,) for row in out for i in range(max(row)+2)]
    return out
ROUTES=patterns()
def patch(old,delta):
    """Reconstruct a definition sheet when the base version is already known."""
    n=number(delta[:3]);at=3+3*n
    if at>=len(delta):raise ValueError('Missing grammar')
    items=[old[i:i+3]for i in range(0,768,3)]
    used=set();cycle=[]
    for i in range(3,at,3):
        value=number(delta[i:i+3]);slot=value%256
        if value>=512 or slot in used:raise ValueError('Invalid cycle')
        used.add(slot);cycle.append(slot)
        if value>=256:
            vals=[items[x]for x in cycle]
            for idx,v in zip(cycle,vals[1:]+vals[:1]):items[idx]=v
            cycle=[]
    if cycle:raise ValueError('Unterminated cycle')
    return ''.join(items)+delta[at:]
def inline(seq):
    """Portable alternative. Pack a route and unique program ordinals, independent of names."""
    parts=list(dict.fromkeys(seq));route=[parts.index(w)for w in seq]
    return str(ROUTES.index(tuple(route))).zfill(3)+''.join(str(int(w)).zfill(3)for w in parts)
class Core:
    def __init__(self,atoms):
        self.ops,self.paths=expand(atoms)
        if len(self.ops)!=256:raise ValueError('Three loaded operations fail the coverage check')
    def install(self,header):
        if len(header)<774 or (len(header)-768)%6:raise ValueError('Invalid definition block')
        nums=[number(header[i:i+3])for i in range(0,768,3)]
        if sorted(nums)!=list(range(256)):raise ValueError('Expected 256 unique names')
        routes={}
        for i in range(768,len(header),6):
            tail=header[i];order=digits(number(header[i+1:i+6]),6)
            n=1+max(order)
            if set(order)!=set(range(n))or tail not in TAGS or (n,tail)in routes or n+(tail!='0')>6:raise ValueError('Invalid rule')
            routes[n,tail]=order
        self.alias=dict(zip(WORDS,nums));self.rules=routes
        return self
    def unpack(self,text):
        items=split(text)
        tag=items.pop()if items[-1]in TAGS[1:]else '0'
        if len(set(items))!=len(items):raise ValueError('Repeated word')
        try:
            order=self.rules[len(items),tag]
            return tuple(self.alias[items[i]]for i in order)
        except KeyError as err:raise ValueError('Unrecognized spelling')from err
    def unpack_inline(self,text):
        if not 6<=len(text)<=21 or len(text)%3:raise ValueError('Bad inline length')
        idx=number(text[:3])
        if idx>=len(ROUTES):raise ValueError("Invalid route")
        order=ROUTES[idx]
        parts=[number(text[i:i+3])for i in range(3,len(text),3)]
        if max(parts)>255 or set(order)!=set(range(len(parts))):raise ValueError('Invalid inline payload')
        return tuple(parts[i]for i in order)
    def execute(self,text,state,standalone=False):
        if len(state)!=6 or set(state)-set('0123'):raise ValueError('Expected six starting digits')
        seq=self.unpack_inline(text)if standalone else self.unpack(text)
        return ''.join(str(self.ops[x][int(s)])for x,s in zip(seq,state))

# The packed form ranks all equality patterns by number of arguments, then by route.
# The first occurrence of each distinct operation defines its argument number.
from bisect import bisect_right
ORDER=sorted(ROUTES,key=lambda row:(max(row),row))
OFFSETS=[0]
for _row in ORDER:OFFSETS.append(OFFSETS[-1]+256**(max(_row)+1))
START=dict(zip(ORDER,OFFSETS))
def pack(seq):
    if len(seq)!=6 or any(int(x)!=x or x<0 or x>=256 for x in seq):raise ValueError('Expected six operation indices')
    parts=list(dict.fromkeys(map(int,seq)))
    route=tuple(parts.index(int(w))for w in seq)
    return str(START[route]+int.from_bytes(bytes(parts),'big'))
def unpack_packed(text):
    if not 1<=len(text)<=len(str(OFFSETS[-1]))or text.startswith('0')and len(text)>1:raise ValueError('Bad numeric framing')
    val=number(text)
    if val>=OFFSETS[-1]:raise ValueError('Value outside packed range')
    idx=bisect_right(OFFSETS,val)-1
    route=ORDER[idx]
    parts=(val-OFFSETS[idx]).to_bytes(max(route)+1,'big')
    if len(set(parts))!=len(parts):raise ValueError('Unused code for duplicated operation IDs')
    return tuple(parts[i]for i in route)
def execute_packed(runtime,text,state):
    if len(state)!=6 or set(state)-set('0123'):raise ValueError('Expected six starting digits')
    return ''.join(str(runtime.ops[op][int(s)])for op,s in zip(unpack_packed(text),state))
