from pathlib import Path
from hashlib import sha256
base=Path(__file__).resolve().parent/'history/1.8'
out=base/'Pair-1.8.zip'
data=b''.join((base/('Pair-1.8.zip.part'+suffix)).read_bytes() for suffix in ('1','2'))
if sha256(data).hexdigest()!='81e40ea4acd3d6475e20239d0d88f3da51b68936e181731b420583346f298706':raise ValueError('Unexpected 1.8 file digest')
if out.exists()and out.read_bytes()!=data:raise FileExistsError(out)
if not out.exists():out.write_bytes(data)
print('Verified',out.name,len(data),'bytes')
