"""Build a self-contained offline VMV 2.1 laboratory."""
from evolve import *
import base64
def build(root):
    out={}
    for k in SEEDS:
        d=root/str(k)
        old=load(datafile(k,'V2.npz'))
        tensors={n:base64.b64encode(w.astype('<f4').tobytes()).decode()for n,w in old.items()}
        setup={}
        for name in ['free','guard','extended']:
            wire=read(d/f'{name}-wire.json')
            setup[name]=dict(header=wire['header'],body=wire['messages'])
        new=load(d/'core0.npz')
        out[k]=dict(tensors=tensors,slots=founder(k).lex[list(CORE)].tolist(),new=new['action'][4:7].argmax(2).tolist(),setup=setup,
            original=read(d/'V2-wire.json')['messages'],extra=read(d/'extended-packed.json'),extraTruth=full.tables[np.vstack(read(d/'novel.json'))].tolist())
    def native(panel,name):
        a=[r for r in rows(root/'native.csv')if r['panel']==panel and r['sent']==name]
        return sum(int(r['correct'])for r in a)/sum(int(r['cases'])for r in a)
    stats={}
    for name in ['free','guard','extended']:
        q=[r for r in rows(root/'costs.csv')if r['format']==name]
        stats[name]=dict(older=native('VMV2',name),g1=native('VMV1.9',name),gate=native(name if name!='extended'else'free',name),
                         **{n:sum(int(r[n]or 0)for r in q)/8 for n in ['body','header','delta','commands','changed']})
    blob=dict(lines=out,alpha=full.units,packed=read(root/'1800/original-packed.json'),truth=full.tables[np.vstack(world(256)['test'])].tolist(),stats=stats)
    html=(BASE/'lab.template').read_text().replace('/*__DATA__*/',json.dumps(blob,separators=(',',':'))).replace('/*__CODE__*/',(BASE/'lab.js').read_text())
    (BASE/'Pair-2.1.html').write_text(html)
if __name__=='__main__':build(arguments().root)
