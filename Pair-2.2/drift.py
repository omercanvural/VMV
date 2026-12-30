"""Genuine VMV 2.1 lexical changes on saved 2.0 readers. Keep the syntax control separate."""
from trials import *
def match_words(old,young,x):
    # Resolve each occurrence from scratch. No cross-message dictionary.
    changed=x.copy();asked=0;calls=0
    for i,line in enumerate(x):
        for j,w in enumerate(line):
            if w not in OPS:continue
            a=clarify(old,Speaker(young,w).reply)
            calls+=len(a.rounds);asked+=1
            if a.binding is None:raise ValueError('Unresolved cold focus')
            changed[i,j]=a.binding
    return changed,asked,calls
def metric(net,x,s,y):
    return int(sum((net.direct(x,s[i:i+len(x)])==y[i:i+len(x)]).all(1).sum()for i in range(0,len(y),len(x))))
def run_drift(z):
    root,k=z
    pre=speaker_policy(k,'V2');post=speaker_policy(k,'speaker')
    a=Frozen(k,'V2');b=Frozen(k,'speaker')
    alias_only=copy.deepcopy(pre);alias_only.lex=post.lex.copy()
    syntax_only=copy.deepcopy(post);syntax_only.lex=pre.lex.copy()
    g=skeleton(256)['test']
    prog=np.vstack(g);rng=np.random.default_rng(26100000+k)
    s=rng.integers(4,size=(len(prog)*16,6),dtype='i')
    y=full.tables[np.tile(prog,(16,1)),s]
    utter=lambda p:np.vstack([p.emit(h)for h in g])
    before=utter(pre);after=utter(post)
    lex=utter(alias_only);syntax=utter(syntax_only)
    # The sender uses its own current word. No mapping or old surface form is given to the listener.
    result=[]
    for word in OPS:
        if pre.lex[word]==post.lex[word]:continue
        x=post.lex[word]
        u=clarify(a,Speaker(b,x).reply)
        result.append(dict(line=k,focus=ABC[x],resolved=ABC[u.binding]if u.binding else None,
             prior=ABC[pre.lex[word]],match=int(u.binding==pre.lex[word]),turns=summary(u)))
    csvfile(root/str(k)/'renames.csv',result)
    recovered,requests,questions=match_words(a,b,after)
    recovered_lex,_,_=match_words(a,b,lex)
    a.verify();b.verify()
    return dict(line=k,named=len(result),identified=sum(x['match']for x in result),programs=len(prog),cases=len(s),
             slots=requests,rounds=questions,unchanged=metric(a,before,s,y),lex_raw=metric(a,lex,s,y),
             lex_help=metric(a,recovered_lex,s,y),free_raw=metric(a,after,s,y),free_help=metric(a,recovered,s,y),
             syntax_only=metric(a,syntax,s,y),restored_names=int((recovered==syntax).all(1).sum()))
def stress(root):
    # A plausible but out-of-family meaning. It depends on a second digit.
    # All single-word probes hold the second digit at zero. Test every context.
    out=[]
    for k in LINES:
        model=Frozen(k,'V2')
        assigned=speaker_policy(k,'V2')
        for j,w in enumerate(OPS):
            teacher=Speaker(model,assigned.lex[w])
            guessed=clarify(model,teacher.reply)
            # Out-of-family ground truth is f(x)+neighbor mod 4.
            goal=full.tables[w,:,None]
            true=(goal+np.arange(4)[None,:])%4
            if guessed.binding is not None:
                xx=np.full((4,6),guessed.binding)
                pred=model(xx,np.repeat(np.arange(4)[:,None],6,axis=1))[:,0]
                hits=int((pred[:,None]==true).sum())
            else:hits=0
            out.append(dict(line=k,episode=j,accepted=int(guessed.binding is not None),correct=hits,cases=16))
        model.verify()
    csvfile(root/'out_of_family.csv',out)
    print('Outside family',sum(t['correct']for t in out),len(out)*16)
if __name__=='__main__':
    a=opts()
    with ProcessPoolExecutor(a.workers)as pool:r=list(pool.map(run_drift,[(a.root,k)for k in LINES]))
    csvfile(a.root/'drift.csv',r)
    print({n:sum(t[n]for t in r)for n in r[0]})
    stress(a.root)
