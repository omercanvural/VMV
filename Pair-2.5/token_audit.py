"""Count complete message payloads, keeping the two directions separate."""
from encoding25 import *
import hashlib,subprocess,json,argparse

def audit(path):
    from tokenizers import Tokenizer
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest=='aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4'
    q=Tokenizer.from_file(str(path))
    alphabet=game.read(UP/'data/alphabet.json')
    names=[a+b for a in ROOTS for b in ROOTS]
    terms=sorted(set(names+alphabet+list(game.ABC)))
    script="""const tok=require('js-tiktoken').getEncoding('o200k_base');
    console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf-8')).map(x=>tok.encode(x))))"""
    o=json.loads(subprocess.check_output(['node','-e',script],input=json.dumps(terms).encode(),cwd=HERE))
    records={s:[z,q.encode(s,add_special_tokens=False).ids]for s,z in zip(terms,o)}
    assert all(len(v)==1 for term in names+list(game.ABC)for v in records[term])
    game.dump(HERE/'data25/tokens.json',dict(source='Qwen/Qwen3-0.6B/tokenizer.json',sha256=digest,
              tokenizers=['o200k_base','Qwen3-0.6B'],ids=records))
    print(len(terms),'payloads checked, all 256 names and 62 legal replies single-token on both tokenizers')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('tokenizer',type=Path)
    audit(p.parse_args().tokenizer)
