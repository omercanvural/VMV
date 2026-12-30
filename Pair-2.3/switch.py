"""Transfer a grammar cache across distinct historical speakers, holding vocabulary fixed."""
from study import *
def run(root):
    rows=[]
    for k in LINES:
        old=Frozen(k,'V2')
        b=Frozen(k,'speaker')
        programs,x,s,y=data(k)
        current=Source(b)
        order=native_order(old)
        mapped,good,records=session(k,old,b,x)
        old.verify();b.verify()
        for previous in LINES:
            if previous==k:continue
            foreign=Source(Frozen(previous,'speaker'))
            cache={key:infer(key[0],lambda q:foreign.respond(*key,q))for key in oracle(previous)}
            observed=set();first=changed=undetected=cost=0
            safe=[];stale=[];guard=[]
            for v,rec in zip(mapped,records):
                n,t=key=tuple(rec['form'])
                fresh=np.array(list(map(int,rec['route'])))
                prior=cache.get(key)
                is_new=key not in observed
                if is_new:observed.add(key)
                r=fresh if prior is None else prior[0]
                if prior is None:
                    fixed=fresh
                    if is_new:cost+=len(rec['grammar'])
                else:
                    a=current.respond(n,t,'7')
                    fixed=r if prior[1][0][1]==a else fresh
                    if is_new:
                        first+=1
                        changed+=int(np.any(fresh!=r))
                        undetected+=int(np.any(fresh!=fixed))
                        cost+=1 if prior[1][0][1]==a else len(rec['grammar'])
                stale.append(v[:n][r][order]);guard.append(v[:n][fixed][order]);safe.append(v[:n][fresh][order])
            assert np.array_equal(safe,good)
            rows.append(dict(previous=previous,current=k,shared=first,changed=changed,missed=undetected,
                             attempts=len(programs)*len(s),stale=metric(old,np.array(stale),s,y),
                             check_one=metric(old,np.array(guard),s,y),check_all=metric(old,good,s,y),
                             one_cost=cost,all_cost=sum(len(r['grammar'])for r in records if r['new'])))
    wr(root/'switch.csv',rows)
    print({col:sum(r[col]for r in rows)for col in list(rows[0])[2:]})
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path,nargs='?',default=Path('runs'));run(a.parse_args().root)
