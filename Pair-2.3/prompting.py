"""Post-hoc test. Compare Qwen question selection with a shorter prompt and raw traces."""
from qwen import *
def instruction(r,j,kind):
    prev=fmt(r['turns'][:j])
    if kind=='short':
        return (f"Write the NEXT question digit. There are {r['n']} slots. Use this order for the number of slots.\n"
            "2 -> 7 0\n3 -> 7 8 0\n4 -> 7 8 0\n5 -> 7 8 9 0\n6 -> 7 8 9 0\n"
            f"Already asked (question followed by reply): {prev}\nNext digit:")
    if kind=='raw':
        return ("2 - =7\n2 7F =0\n3 - =7\n3 7F =8\n3 7F 8e =0\n4 - =7\n4 7G =8\n4 7G 8z =0\n"
              "5 - =7\n5 7F =8\n5 7F 8Y =9\n5 7F 8Y 9A =0\n6 - =7\n6 7K =8\n6 7K 8B =9\n6 7K 8B 91 =0\n"
              f"{r['n']} {prev} =")
    raise ValueError(kind)
def test_alt(model,engine,root,threads=2):
    assert digest(Path(model))==Q4
    dest=root/'q4'
    # Use two held-out lineages and both members of every counterfactual pair.
    tests=read(dest/'cases.json')
    for kind in ['short','raw']:
        rows=[]
        with running_server(model,engine,threads,0)as url:
            c=Model(url)
            for idx,r in enumerate(tests):
                if r['line']not in (1806,1807):continue
                for j,g in enumerate([q for q,a in r['turns']]+['0']):
                    p=instruction(r,j,kind)
                    if kind=='short':rec=ask(c,p)
                    else:
                        v=c.post('/completion',dict(prompt=p,temperature=0,seed=42,cache_prompt=True,stream=False,
                           n_predict=1,grammar='root ::= [0789]'))
                        rec=dict(prompt=p,answer=v['content'],input_tokens=v['tokens_evaluated'],output_tokens=v['tokens_predicted'])
                    rows.append(dict(idx=idx,step=j,gold=g,**rec))
        wrz(dest/(kind+'.json.gz'),rows)
        print(kind,tab(rows),flush=True)
def tab(rows):
    correct=[t['answer']==t['gold']for t in rows]
    episodes={t['idx']for t in rows}
    return dict(n=len(rows),correct=sum(correct),episodes=len(episodes),perfect=sum(all(t['answer']==t['gold']for t in rows if t['idx']==i)for i in episodes),
         input_tokens=sum(t['input_tokens']for t in rows),outputs=dict(collections.Counter(v['answer']for v in rows)))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--model',type=Path,required=True);a.add_argument('--engine',required=True)
    a.add_argument('--root',type=Path,default=Path('runs'))
    test_alt(**vars(a.parse_args()))
