"""Direct local Qwen trials. The model receives formatted observations, never the gold field."""
from local import Model,running_server
from study import *
import time,hashlib,collections,subprocess,itertools
Q4='ac2d97712095a558e31573f62f466a3f9d93990898b0ec79d7c974c1780d524a'
Q8='9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031'
def samples():
    rng=np.random.default_rng(230617)
    all_cases=[]
    for k in LINES:
        post=policy(k,'speaker');sp=Frozen(k,'speaker');sources=Source(sp)
        for (n,t),true in sorted(oracle(k).items()):
            r,turns=infer(n,lambda q:sources.respond(n,t,q))
            assert np.array_equal(true,r)
            # Uniform input. Choose distinct familiar actions with different outputs at adjacent slots.
            d=int(rng.integers(4))
            while True:
                w=rng.choice(OPS,n,replace=False)
                v=sp(np.repeat(w[:,None],6,1),np.full((n,6),d))[:,0]
                if np.all(v!=np.roll(v,1)):break
            for j in (0,1):
                run=(r+j)%n
                # Counterfactual twin advances each source operand by one slot.
                tw=turns if j==0 else [[str(7+i),enc((run>>i)&1)]for i in range((n-1).bit_length())]
                all_cases.append(dict(line=k,id=len(all_cases)//2,twin=j,word=spell(w)+(ABC[t]if t else ''),
                      start=str(d)*6,n=n,values=digits(v),turns=tw,route=digits(run),target=digits(v[run])))
    return all_cases

ASK="""There are n action slots. Ask for the next missing bit of their indices, lowest bit first. For 2 slots request 7. For 3 or 4 slots request 7 then 8. For 5 or 6 request 7 then 8 then 9. Each pair below shows a previous question and its answer. After the required questions output 0 to stop. Return only the next digit.
n=2 history=- next=7
n=2 history=7F next=0
n=4 history=7e next=8
n=5 history=7r 8B next=9
n=6 history=7r 8B 9c next=0"""
COMMON="""Copy from an ordered list of digits into six output positions. Slots start at index 0. Use the route to select a digit for each position. Return only the six result digits."""
HOW="""Each question gives one bit of the six slot indices. 7 gives the ones bits, 8 the twos bits, 9 the fours bits. Add the contributions by column from left to right. Missing upper bits are zero."""
def fmt(turns):return ' '.join(q+a for q,a in turns)or '-'
def asktext(r,j):
    return ASK+f"\nn={r['n']} history={fmt(r['turns'][:j])} next="
def view(r,kind):
    if kind=='blind':return 'unknown'
    if kind=='route':return r['route']
    if kind=='expanded':return ' '.join(q+'='+digits(decode(a))for q,a in r['turns'])
    return fmt(r['turns'])
def user(r,kind):
    how={'blind':'The route is unknown. Make a guess.','route':'A six-digit route gives one source index per position.',
        'expanded':HOW,'compact':HOW+' Each reply is a character from '+BASE62+'. Convert its zero-based rank plus one to six binary digits.'}[kind]
    text=COMMON+' '+how
    if kind!='blind':
        for vals,path in [('13','010110'),('0231','321023')]:
            rr=np.array(list(map(int,path)))
            turns=[[str(7+i),enc((rr>>i)&1)]for i in range((len(vals)-1).bit_length())]
            text+='\nvalues='+vals+' route='+view(dict(turns=turns,route=path),kind)+' result='+''.join(vals[i]for i in rr)
    return text+'\nvalues='+r['values']+' route='+view(r,kind)+' result='
def ask(client,question,count=1):
    p=client.post('/apply-template',dict(messages=[dict(role='user',content=question)],chat_template_kwargs={'enable_thinking':False}))['prompt']
    gram='root ::= '+('[0789]'if count==1 else ' '.join(['[0-3]']*6))
    t=time.monotonic()
    r=client.post('/completion',dict(prompt=p,temperature=0,seed=42,cache_prompt=True,stream=False,n_predict=count,grammar=gram))
    assert len(r['content'])==count==r['tokens_predicted']
    return dict(prompt=p,answer=r['content'],input_tokens=r['tokens_evaluated'],output_tokens=count,
                elapsed_ms=round((time.monotonic()-t)*1000,2))
def test(model,engine,root,threads=None):
    cases=samples()
    path=Path(model)
    with path.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    label={Q4:'q4',Q8:'q8'}.get(sha,sha[:8])
    if threads is None:threads=2 if label=='q8' else 6
    dest=root/label
    dest.mkdir(parents=True,exist_ok=True)
    save(dest/'model.json',dict(sha256=sha,threads=threads,seed=42,temperature=0,engine=subprocess.run([engine,'--version'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout.strip()))
    save(dest/'cases.json',cases)
    print('Model',label,sha,flush=True)
    with running_server(path,engine,threads,0)as url:
        c=Model(url)
        tok={a:c.tokens(a)for a in BASE62}
        assert all(len(v)==1 for v in tok.values())
        for key in ['014','234']+[f'{a}{b}'for a in range(4)for b in range(4)]:tok[key]=c.tokens(key)
        save(dest/'tokens.json',tok)
        for kind in ['ask','compact','expanded','route','blind']:
            rows=[];seen={}
            def invoke(text,n=1):
                if label=='q8' and text in seen:
                    return dict(seen[text],reused=True,elapsed_ms=0)
                res=ask(c,text,n)
                seen[text]=res
                return res
            for idx,r in enumerate(cases):
                if kind=='ask':
                    for j,g in enumerate([q for q,a in r['turns']]+['0']):
                        rows.append(dict(idx=idx,step=j,gold=g,**invoke(asktext(r,j))))
                else:
                    rows.append(dict(idx=idx,gold=r['target'],**invoke(user(r,kind),6)))
            wrz(dest/(kind+'.json.gz'),rows)
            print(label,kind,len(rows),sum(r['gold']==r['answer']for r in rows),flush=True)
    save(dest/'summary.json',score(dest))
def score(dest):
    cases=read(dest/'cases.json')
    result={}
    masks=[]
    for kind in ['ask','compact','expanded','route','blind']:
        rows=rdz(dest/(kind+'.json.gz'))
        vals=dict(messages=len(rows),correct=sum(a['gold']==a['answer']for a in rows),
                  input_tokens=sum(a['input_tokens']for a in rows),output_tokens=sum(a['output_tokens']for a in rows),
                  elapsed_ms=round(sum(a['elapsed_ms']for a in rows),1))
        if kind=='ask':
            for j,r in enumerate(cases):
                subset=[t for t in rows if t['idx']==j]
                assert len(subset)==len(r['turns'])+1
                masks.append(all(v['answer']==v['gold']for v in subset))
            vals.update(perfect_dialogues=sum(masks),first_correct=sum(t['step']==0 and t['answer']==t['gold']for t in rows),
                        histogram=dict(collections.Counter(t['answer']for t in rows)))
        else:
            vals.update(digits=sum(x==y for t in rows for x,y in zip(t['gold'],t['answer'])),
                pairs=sum(a['gold']==a['answer']and b['gold']==b['answer']for a,b in zip(rows[::2],rows[1::2])),
                changes=sum(a['answer']!=b['answer']for a,b in zip(rows[::2],rows[1::2])),
                combined=sum(m and t['gold']==t['answer']for m,t in zip(masks,rows)))
        result[kind]=vals
    return result
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--model',type=Path,required=True)
    a.add_argument('--engine',required=True)
    a.add_argument('--root',type=Path,default=Path('runs'))
    a.add_argument('--threads',type=int)
    args=a.parse_args();test(**vars(args))
