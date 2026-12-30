"""Copy byte-for-byte benchmark inputs, independent of the construction of the receiver."""
from inputs import BASE,LINES,read,save,digest
from pathlib import Path
import shutil,sys
TAGS=('v17','v18','G0','G1','G2','G3','G4','G5','V2','B6')
def load(root=BASE.parent/'Pair-2.2'):
    files={}
    for k in LINES:
        for t in (*TAGS,'speaker'):
            for ext in ['npz','json'] if t in ('V2','speaker') else ['npz']:
                f=Path('frozen')/str(k)/(t+'.'+ext)
                files[str(f)]=digest(root/f)
                (BASE/f).parent.mkdir(exist_ok=True,parents=True)
                if not (BASE/f).exists():shutil.copyfile(root/f,BASE/f)
                assert digest(BASE/f)==files[str(f)]
    for n in ['runs/drift.csv']:
        dest=BASE/'baseline.csv'
        if not dest.exists():shutil.copyfile(root/n,dest)
        assert digest(dest)==digest(root/n)
        files[dest.name]=digest(dest)
    save(BASE/'manifest.json',files)
if __name__=='__main__':load()
