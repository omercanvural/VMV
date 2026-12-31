"""Visible token counting. No API calls or model execution."""
from pathlib import Path
import json,hashlib,subprocess
HERE=Path(__file__).resolve().parent

def count(texts,tokenizer):
    from tokenizers import Tokenizer
    import tokenizers
    sha=hashlib.sha256(tokenizer.read_bytes()).hexdigest()
    assert sha=='aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4'
    q=Tokenizer.from_file(str(tokenizer))
    javascript="""const {getEncoding}=require('js-tiktoken')
const t=getEncoding('o200k_base')
const strings=JSON.parse(require('fs').readFileSync(0,'utf8'))
process.stdout.write(JSON.stringify(strings.map(s=>t.encode(s).length)))"""
    items=sorted(texts)
    o=json.loads(subprocess.check_output(['node','-e',javascript],cwd=HERE,input=json.dumps(items).encode()))
    qs=[len(s.ids) for s in q.encode_batch(items,add_special_tokens=False)]
    assert len(items)==len(o)==len(qs)
    return {'o200k':dict(zip(items,o)),'qwen':dict(zip(items,qs))},dict(
        qwen='Qwen/Qwen3-0.6B',sha256=sha,tokenizers=tokenizers.__version__,
        o200k='js-tiktoken 1.0.21 o200k_base',distinct_texts=len(items))
