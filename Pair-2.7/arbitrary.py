"""Exploratory representation sizes on the 1,024 random tables from VMV 2.6."""
from cost import count
from study import *
from expansion import spell

def audit(dest,tokenizer):
    rng=random.Random(265104)
    tables=[bytes(rng.randrange(4) for _ in range(64)) for _ in range(1024)]
    groups={'expression':[spell(v) for v in tables],
            'root_table':[pack(v) for v in tables],
            'hex_table':[pack(v).translate(str.maketrans(ROOTS,'0123456789abcdef')) for v in tables]}
    digest=hashlib.sha256(''.join(groups['expression']).encode()).hexdigest()
    assert digest==json.loads((V26/'runs'/'expansion.json').read_text())['expr_sha256']
    counts,_=count({v for arr in groups.values() for v in arr},tokenizer)
    result={k:dict(characters=len(arr[0]),n=len(arr),
             **{tok:round(mean(enc[v] for v in arr),4) for tok,enc in counts.items()})
            for k,arr in groups.items()}
    print(result)
    save(dest/'arbitrary.json',result)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('tokenizer',type=Path)
    audit(**vars(p.parse_args()))
