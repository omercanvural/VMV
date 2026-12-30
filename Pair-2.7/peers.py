"""Frozen VMV 2.6 readers with symbolic invention and membership-query teaching."""
from pathlib import Path
from itertools import permutations, combinations
from dataclasses import dataclass
import sys

HERE = Path(__file__).resolve().parent
V26 = HERE.parent / 'Pair-2.6'
sys.path.append(str(V26))
from vmv26 import Kernel, ROOTS, VARS, Program, domain
from expansion import unary

NAMES = 'DEFGHIJK'
IDS = (2601, 2602, 2603)
DIGITS = 'bcel'
FULL = (1 << 64) - 1
PERMS = tuple(permutations(range(4)))

def address(i):
    if not 0 <= i < 64:
        raise ValueError('Invalid context')
    return ROOTS[i//16] + ROOTS[i%16]

def index(pair):
    if len(pair) != 2 or pair[0] not in ROOTS[:4]:
        raise ValueError('Invalid question')
    return ROOTS.index(pair[0])*16 + ROOTS.index(pair[1])

def pack(table):
    if len(table) != 64 or any(v > 3 or v < 0 for v in table):
        raise ValueError('Invalid result table')
    return ''.join(ROOTS[4*a+b] for a,b in zip(table[::2], table[1::2]))

def unpack(text):
    if len(text) != 32:
        raise ValueError('Expected 32 letters')
    return bytes(x for c in text for x in divmod(ROOTS.index(c), 4))

def flag(values):
    return sum(1 << i for i, yes in enumerate(values) if yes)

def members(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length()-1
        mask ^= b

# The masks record contexts that would change after altering just one input.
EDGES = [tuple((i,i+d) for i in range(64) if i//d%4 < 3) for d in (16,4,1)]
def useful(t):
    return (all(t.count(v) >= 8 for v in range(4)) and
            all(any(t[i] != t[j] for i,j in pairs) for pairs in EDGES))

@dataclass(frozen=True)
class Rule:
    code: str
    table: bytes

class Reader:
    def __init__(self, seed):
        self.seed = seed
        self.kernel = Kernel(seed)
        self.memory = {}

    def expand(self, code):
        # Insert complete earlier expressions at variable positions, never a later definition.
        out = []
        for c in code:
            if c in NAMES:
                if c not in self.memory:
                    raise ValueError('Unknown name ' + c)
                out.append(self.memory[c].code)
            else:
                out.append(c)
        return ''.join(out)

    def interpret(self, code):
        return self.kernel.compile(self.expand(code))

    def accept(self, message):
        if len(message) < 2 or message[0] not in NAMES or message[0] in self.memory:
            raise ValueError('Invalid or occupied name')
        name, body = message[0], message[1:]
        if body.startswith('0'):
            from expansion import spell
            body = spell(unpack(body[1:]))
        flat = self.expand(body)
        table = self.kernel.compile(flat).table
        self.memory[name] = Rule(flat, table)
        return 'R'

    def execute(self, wire):
        name, sep, payload = wire.partition('0')
        if len(name) != 1 or name not in self.memory or not sep or not payload:
            raise ValueError('Unknown call')
        return Program(self.memory[name].table, 0, 0).run(domain(payload[0]), payload[1:])

class Space:
    """Factorized search. Each test has independent sets of possible true and false arms."""
    def __init__(self, reader, previous=''):
        self.reader = reader
        k = reader.kernel
        source = dict(VARS)
        if previous:
            source[previous] = reader.memory[previous].table
        self.source = source
        def transform(s,p):
            w = unary(p)
            return Rule(s + ('' if w=='bo' else w), source[s].translate(k.words[w]))
        constants = [transform('X', (v,)*4) for v in range(4)]
        arms = [transform(s,p) for s in source for p in PERMS] + constants
        self.arms = sorted(arms,key=lambda r:(len(r.code),r.code))
        self.all_arms = (1 << len(arms))-1
        self.cells = [[flag(r.table[i]==v for r in self.arms) for v in range(4)] for i in range(64)]
        # Compare probe outputs 1 and 0 using the actual frozen conditional table.
        equal = [k.branch[16*i+4] for i in range(16)]
        tests = []
        def add(s,r):
            m = flag(equal[4*a+b] for a,b in zip(source[s], r.table))
            if 0 < m < FULL:
                tests.append((s+r.code,m))
        for s in source:
            for c in constants:
                add(s,c)
        for s,t in combinations(source,2):
            for p in PERMS:
                add(s,transform(t,p))
        self.tests = sorted(tests,key=lambda t:(len(t[0]),t[0]))

    def invent(self, constraints, banned=(), free=False):
        """A constraint is (cell, bit mask of allowed results). No target program enters."""
        bad = [flag(not (allowed & (1 << arm.table[i])) for i,allowed in constraints)
               for arm in self.arms]
        where = [sum(1 << j for j,(i,_) in enumerate(constraints) if mask >> i & 1)
                 for _,mask in self.tests]
        best = None
        limit = 1000
        tried = 0
        def offer(code, table):
            nonlocal best, limit, tried
            tried += 1
            if table in banned or (free and not useful(table)):
                return
            if len(code) < limit or (len(code)==limit and code < best.code):
                best = Rule(code,table)
                limit = len(code)
        for i,a in enumerate(self.arms):
            if not bad[i] and len(a.code)<=limit:
                offer(a.code,a.table)
        for (test,m),t in zip(self.tests,where):
            if len(test)+3 > limit:
                break
            y = [a for a,err in zip(self.arms,bad) if not err & t]
            n = [a for a,err in zip(self.arms,bad) if not err & ~t]
            for a in y:
                if len(test)+len(a.code)+2 > limit:
                    break
                for b in n:
                    if len(test)+len(a.code)+len(b.code)+1 > limit:
                        break
                    code = test+a.code+b.code+'C'
                    if len(code)==limit and code>=best.code:
                        continue
                    table = bytes(u if m>>i&1 else v for i,(u,v) in enumerate(zip(a.table,b.table)))
                    offer(code,table)
        if best is not None:
            assert self.reader.interpret(best.code).table == best.table
        return best, tried

    def start(self):
        return [(m,self.all_arms,self.all_arms) for _,m in self.tests]

    def observe(self, pool, pos, answer):
        allowed = self.cells[pos][answer]
        left, right = [], []
        for mask,a,b in pool:
            if mask >> pos & 1:
                if a & allowed:
                    left.append((mask, a & allowed, b))
            elif b & allowed:
                right.append((mask, a, b & allowed))
        return left+right

    def pick(self, pool, seen):
        """Prefer a query with a small largest surviving block. Ties by cell index."""
        best = None
        total = sum(a.bit_count()*b.bit_count() for _,a,b in pool)
        worst = total
        for i,c in enumerate(self.cells):
            if seen >> i & 1:
                continue
            # Count candidate spellings, including equivalent programs.
            c0,c1,c2,_ = c
            n0=n1=n2=0
            for mask,a,b in pool:
                choices, factor = (a,b.bit_count()) if mask>>i&1 else (b,a.bit_count())
                n0 += (choices & c0).bit_count()*factor
                n1 += (choices & c1).bit_count()*factor
                n2 += (choices & c2).bit_count()*factor
            size = max(n0,n1,n2,total-n0-n1-n2)
            if size < worst:
                worst,best = size,i
                if worst == (total+3)//4:
                    break
        return best

    def guess(self, pool):
        if not pool:
            return None
        options = {m for m,_,_ in pool}
        names = {}
        for s,m in self.tests:
            if m in options:
                names.setdefault(m,s)
        def choice(mask,a,b):
            x,y = self.arms[next(members(a))],self.arms[next(members(b))]
            return x.code if x.code == y.code else names[mask]+x.code+y.code+'C'
        code = min((choice(*e) for e in pool), key=lambda x:(len(x),x))
        return Rule(code,self.reader.interpret(code).table)

def respond(table, question):
    return DIGITS[table[index(question)]]

def probe(space, answer, fixed=False, limit=64):
    """Only a query callback crosses the boundary. It accepts a literal two-letter address."""
    pool = space.start()
    transcript = []
    seen = 0
    early = None
    for step in range(limit):
        pos = space.pick(pool,seen)
        if pos is None:
            break
        if fixed:
            pos = step
        question = address(pos)
        reply = answer(question)
        if len(reply)!=1:
            raise ValueError('Invalid reply')
        transcript.append(question+reply)
        pool = space.observe(pool,pos,DIGITS.index(reply))
        seen |= 1<<pos
        if len(transcript)==4:
            early = space.guess(pool)
        if not pool:
            break
    return space.guess(pool), transcript, early
