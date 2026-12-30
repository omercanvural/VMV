"""Recover the 2.0 reference policies and preexisting checkpoints from an original release."""
from pathlib import Path
import hashlib,zipfile,sys,json
folder=Path(__file__).resolve().parent
def import_history(archive):
    checks={}
    with zipfile.ZipFile(archive)as z:
        for line in range(1800,1808):
            root=f'Pair-2.0/runs/256/{line}/'
            path=f'Pair-2.0/past/256/{line}/'
            for name,src in {'start.json':root+'v2.json','V2.npz':root+'V2-learner.npz',
                    'B6.npz':root+'B6-learner.npz','B6.json':root+'stable/6.json',
                    **{f'G{i}.{ext}':path+f'G{i}.{ext}'for i in range(6)for ext in ['npz','json']},
                    'v17.npz':path+'v17.npz','v17.json':path+'v17.json',
                    'v18.npz':path+'v18-1.npz','v18.json':path+'G0.json'}.items():
                dest=folder/'past'/str(line)/name
                dest.parent.mkdir(exist_ok=True,parents=True)
                data=z.read(src)
                if dest.exists(): assert dest.read_bytes()==data
                else: dest.write_bytes(data)
                checks[str(dest.relative_to(folder))]=[src,hashlib.sha256(data).hexdigest()]
    (folder/'past/sources.json').write_text(json.dumps(checks,indent=2)+'\n')
if __name__=='__main__':import_history(sys.argv[1])
