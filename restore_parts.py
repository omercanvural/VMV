"""Join numbered binary parts without overwriting any differing file."""
from pathlib import Path
from hashlib import sha256
import json
ROOT=Path(__file__).resolve().parent
def join():
    for name,item in json.loads((ROOT/'parts.json').read_text()).items():
        path=ROOT/name
        if not path.resolve().is_relative_to(ROOT):raise ValueError(name)
        data=b''.join((ROOT/p).read_bytes()for p in item['parts'])
        if sha256(data).hexdigest()!=item['sha256']:raise ValueError(name)
        if path.exists()and path.read_bytes()!=data:raise FileExistsError(name)
        if not path.exists():
            with path.open('xb')as f:f.write(data)
        print('Verified',name)
if __name__=='__main__':join()
