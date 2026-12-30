"""Extract the exact small-reader subset from the archived 2.0 release."""
from inputs import BASE,LINES,save,digest
from pathlib import Path
import zipfile,sys,hashlib
SMALL=('v17','v18','G0','G1','G2','G3','G4','G5','V2','B6')
def import_small(path):
    index={}
    with zipfile.ZipFile(path)as archive:
        for k in LINES:
            past=f'Pair-2.0/past/21/{k}/'
            now=f'Pair-2.0/runs/21/{k}/'
            for tag in SMALL:
                net,policy=past+tag+'.npz',past+tag+'.json'
                if tag=='v18':net,policy=past+'v18-1.npz',past+'G0.json'
                if tag=='V2':net,policy=now+'V2-learner.npz',now+'v2.json'
                if tag=='B6':net,policy=now+'B6-learner.npz',now+'stable/6.json'
                for name in (net,policy):
                    dst=BASE/'small'/str(k)/(tag+Path(name).suffix)
                    dst.parent.mkdir(parents=True,exist_ok=True)
                    buf=archive.read(name)
                    if dst.exists():assert dst.read_bytes()==buf
                    else:dst.write_bytes(buf)
                    index[str(dst.relative_to(BASE))]=[name,digest(dst)]
    save(BASE/'small/manifest.json',index)
if __name__=='__main__':import_small(Path(sys.argv[1])if len(sys.argv)>1 else BASE.parent/'history/2.0/Pair-2.0.zip')
