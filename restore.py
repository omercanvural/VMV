"""Restore data archives from the GitHub distribution using only the Python standard library."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parent
def restore():
    from restore_parts import join
    join()
    manifest=ROOT/'CURRENT-SHA256SUMS'
    digests={p:h for h,p in (s.split('  ',1)for s in manifest.read_text().splitlines())}
    files=[]
    for archive in sorted(ROOT.glob('Pair-*/measurements.zip')):
        print('Checking',archive.relative_to(ROOT))
        with ZipFile(archive)as z:
            for name in z.namelist():
                path=ROOT/name
                if name not in digests or not path.resolve().is_relative_to(archive.parent.resolve()):
                    raise ValueError(name)
                data=z.read(name)
                if hashlib.sha256(data).hexdigest()!=digests[name]:raise ValueError(name)
                if path.exists()and data!=path.read_bytes():raise FileExistsError(path)
                files.append((path,data))
    for path,data in files:
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb')as f:f.write(data)
    subprocess.run([sys.executable,str(ROOT/'restore18.py')],check=True)
    for check in ['SHA256SUMS','CURRENT-SHA256SUMS']:
        for entry in (ROOT/check).read_text().splitlines():
            sha,name=entry.split('  ',1)
            if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=sha:raise ValueError(name)
    print('Restored and checked',len(files),'data files. All release and working-tree hashes passed.')
if __name__=='__main__':restore()
