"""Adaptive categorical sender. The partner is accessible only via game feedback."""
from task import np,full
from player import Receiver

TAGS=np.array([full.ids[w] for w in 'atzouvfE'])
def words(size):
    return np.array([full.ids[t] for t in full.number][:size])
def width(size):
    return size+12

def structure(row):
    # Equality pattern and representatives, computed without data-generator labels.
    unique=list(dict.fromkeys(row))
    return ''.join(str(unique.index(w)+1) for w in row), tuple(row.index(w) for w in unique)

def frame(raw):
    out=np.zeros((len(raw),6),dtype=np.int32)
    out[:,:raw.shape[1]]=raw
    return out

class Policy:
    def __init__(self,size):
        self.size=size
        self.lex=np.arange(width(size),dtype=np.int32)
        self.forms={}
    def emit(self,rows):
        # The simulator groups equal patterns for speed. No group identifier on the wire.
        key,_=structure(rows[0].tolist())
        positions,tag=self.forms[key]
        out=np.zeros_like(rows)
        out[:,:len(positions)]=self.lex[rows[:,positions]]
        if tag:out[:,len(positions)]=tag
        return out
    def export(self):
        return dict(size=self.size,lex=self.lex.tolist(),forms=self.forms)
    @classmethod
    def restore(cls,d):
        p=cls(d['size'])
        p.lex=np.array(d['lex'],dtype=np.int32)
        p.forms=d['forms']
        return p

def draw(pool,rng,count):
    return [group[rng.integers(len(group),size=count)] for group in pool]

def context(rows,rng):
    s=rng.integers(0,4,size=rows.shape,dtype=np.int32)
    return s,full.tables[rows,s].astype(np.int32)

