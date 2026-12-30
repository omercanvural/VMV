"""Exploratory tests after the main study. No model updates or new wire symbols."""
from vmv26 import Kernel, ROOTS, RUNS
import argparse, hashlib, json, random
from pathlib import Path

def unary(outputs):
    a, b, c, d = outputs
    return ROOTS[4*a+b] + ROOTS[4*c+d]

def select(var, branches):
    """Four-way branch using a chain of three standard equality expressions."""
    other = branches[3]
    for i in (2, 1, 0):
        constant = 'X' + unary([i]*4)
        other = var + constant + branches[i] + other + 'C'
    return other

def spell(values):
    """Encode F(X,Y,Z). The index of a cell is 16*X + 4*Y + Z."""
    if len(values) != 64 or any(d not in range(4) for d in values):
        raise ValueError('Expected 64 digits from 0 to 3')
    leaves = ['Z' + unary(values[i:i+4]) for i in range(0, 64, 4)]
    return select('X', [select('Y', leaves[i:i+4]) for i in range(0, 16, 4)])

def retrieve(data, position):
    """Send a literal schedule for one-based selection, using a single saved value."""
    if not 1 <= position <= len(data) or any(c not in 'bce' for c in data):
        raise ValueError('Expected nonempty trits b,c,e and an in-range position')
    frames = ''.join(('b' if i == position else 'a') + c
                     for i, c in enumerate(data[1:]+'b', 1))
    return 'YYttZYC0' + data[0] + frames + 'cl'

def audit(root):
    kernels = {s: Kernel(s, root) for s in (2601, 2602, 2603)}
    rng = random.Random(265104)
    tables = [bytes(rng.randrange(4) for _ in range(64)) for _ in range(1024)]
    assert len(set(tables)) == len(tables)
    programs = [spell(v) for v in tables]
    assert all(len(p) == 123 and p.count('C') == 15 for p in programs)
    n = 3**6
    # The six input streams label the 729 positions with distinct base-three addresses.
    data = [''.join('bce'[i//3**k%3] for i in range(n)) for k in range(6)]
    scores = {}
    for seed, kernel in kernels.items():
        exact = sum(kernel.compile(p).table == v for p, v in zip(programs, tables))
        signatures = set()
        correct = 0
        for i in range(1, n+1):
            signature = ''
            for d in data:
                result = kernel.run(retrieve(d, i))
                correct += result == d[1:] + 'b' + d[i-1]
                signature += result[-1]
            signatures.add(signature)
        scores[str(seed)] = dict(tables_exact=exact, selections_exact=correct,
                                 distinct_signatures=len(signatures))
        assert exact == len(tables) and correct == len(data)*n and len(signatures) == n
    return dict(generator_seed=265104, tables=len(tables), contexts=64, expr_chars=123,
                conditions=15, expr_sha256=hashlib.sha256(''.join(programs).encode()).hexdigest(),
                positions=n, streams=len(data), frames=n+1, trials_per_seed=n*len(data), scores=scores)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path, nargs='?', default=RUNS)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    result = audit(args.root)
    path = args.root/'expansion.json'
    if args.record:
        path.write_text(json.dumps(result, indent=2)+'\n')
    else:
        assert result == json.loads(path.read_text())
    print(json.dumps(result, indent=2))
