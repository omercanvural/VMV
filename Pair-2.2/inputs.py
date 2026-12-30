"""Provenance for all archived receivers and the eight preexisting VMV 2.1 speakers."""
from pathlib import Path
import json,hashlib,sys,shutil
BASE=Path(__file__).resolve().parent
LINES=tuple(range(1800,1808))
FAMILIES={'v17':'1.7','v18':'1.8',**{f'G{i}':'1.9'for i in range(6)},'V2':'2.0','B6':'2.0 B6',
          **{b+str(j):'2.1 '+b for b in ['free','guard']for j in range(6)}}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2)+'\n')
def source(root):
    checks={}
    for line in LINES:
        for tag in [*FAMILIES,'speaker']:
            old=root/'past'/str(line)
            now=root/'runs'/str(line)
            if tag=='speaker':net=now/'free-new.npz';policy=now/'free/6.json'
            elif tag.startswith(('free','guard')):
                stem=now/tag[:-1]/tag[-1]
                net=stem.with_suffix('.npz');policy=stem.with_suffix('.json')
            else:net=old/(tag+'.npz');policy=old/(('start'if tag=='V2'else tag)+'.json')
            for file in (policy,net):
                dst=BASE/'frozen'/str(line)/(tag+file.suffix)
                dst.parent.mkdir(parents=True,exist_ok=True)
                if dst.exists():assert digest(dst)==digest(file)
                else:shutil.copyfile(file,dst)
                checks[str(dst.relative_to(BASE))]=[str(file.relative_to(root)),digest(file)]
    save(BASE/'frozen/manifest.json',checks)
if __name__=='__main__':source(Path(sys.argv[1])if len(sys.argv)>1 else BASE.parent/'Pair-2.1')
