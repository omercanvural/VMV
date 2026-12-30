"""Post-study packed form. The protocol is fixed before generating fresh meanings."""
from protocol import *
from core import pack,unpack_packed,execute_packed
from trial import evaluate
def fresh(seed=317001):
    # Every equality shape, uniform distinct effects. Exclude the development and historical corpus.
    rng=np.random.default_rng(seed)
    seen={tuple(p)for groups in world(256).values()for group in groups for p in group}
    result=[]
    for row in ROUTES:
        setrows=[]
        while len(setrows)<64:
            ids=rng.choice(IDS,max(row)+1,replace=False)
            key=tuple(ids[i]for i in row)
            if key not in seen:seen.add(key);setrows.append(key)
        result.append(np.array(setrows,dtype='i'))
    return result
def test(root):
    meter=Meter()
    data=[];reads=[]
    line=root/'1800'
    atoms=load(line/'core0.npz')['action'][4:7].argmax(2).tolist()
    c=Core(atoms)
    tests=[('original',0,world(256)['test']),('fresh',0,fresh())]+[('extended',k,[np.array(g)for g in read(root/str(k)/'novel.json')])for k in SEEDS]
    for suite,k,g in tests:
        programs=np.vstack(g);indices=INDEX[programs]
        encoded=[pack(seq)for seq in indices]
        assert len(set(encoded))==len(encoded)
        unpacked=np.array([unpack_packed(t) for t in encoded])
        assert np.array_equal(unpacked,indices)
        expected=full.tables[programs]
        # All four digit values at every position cover every start.
        exact=(np.array(c.ops)[unpacked]==expected).all((1,2))
        assert exact.all()
        nums=[''.join(str(int(full.number[full.units[j]])).zfill(3)for j in p)for p in programs]
        alt=[inline(seq.tolist())for seq in indices]
        cost,flat,old=meter.count([encoded,nums,alt])
        data.append(dict(suite=suite,line=k,count=len(encoded),exact=int(exact.sum()),packed=cost,flat=flat,inline=old))
        if suite=='fresh':
            for a,b in zip(encoded,nums):reads.append(dict(packed=a,explicit=b))
        else:save((line if not k else root/str(k))/f'{suite}-packed.json',encoded)
    meter.close()
    write(root/'compact.csv',data);write(root/'fresh.csv',reads)
    print(data[:2])
if __name__=='__main__':test(arguments().root)
