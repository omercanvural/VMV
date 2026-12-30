'use strict'
const $=s=>document.getElementById(s),abc=db.alphabet,letters='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
const ids=Object.fromEntries(abc.map((v,k)=>[v,k])),ops=abc.map((_,i)=>i).filter(i=>i>=4&&(i<25||i>=33))
const seq=n=>Array.from({length:n},(_,j)=>j),flat=a=>a.join(''),spell=a=>a.map(w=>abc[w]).join('')
const unpack=s=>new Float32Array(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer)
const net=t=>Object.fromEntries(Object.entries(t).map(([k,v])=>[k,unpack(v)]))
const parse=text=>text.match(/[a-zA-Z]|[0-9]{3}/g).map(t=>ids[t])
const argmax=a=>a.indexOf(Math.max(...a))
function soft(z){const m=Math.max(...z),a=z.map(t=>Math.exp(t-m)),sum=a.reduce((b,c)=>b+c);return a.map(x=>x/sum)}
function act(p,w,d){let i=w*16+d*4;return argmax(p.action.subarray(i,i+4))}
function infer(p,x,s){
 const n=x.length,tail=x.at(-1)
 return s.map((d,i)=>{
  const a=soft(x.map((w,j)=>p.base[i*6+j]+p.len[n*36+i*6+j]+p.gate[tail*36+i*6+j]))
  const out=[0,0,0,0]
  x.forEach((w,j)=>{
   const b=soft(seq(4).map(k=>p.action[w*16+d*4+k]))
   for(let k=0;k<4;k++)out[k]+=a[j]*b[k]
  })
  return argmax(out)
 })
}
const shift=a=>[a.at(-1),...a.slice(0,-1)]
function probe(p,n,tag,b){
 const x=seq(n).map(i=>p.bank[(i>>b)&1][i])
 if(tag)x.push(tag)
 return infer(p,x,[0,0,0,0,0,0])
}
function prepare(p){p.bank=[0,1].map(d=>ops.filter(w=>act(p,w,0)===d).slice(0,6));return p}
function link(k){
 if(k===line)return
 line=k
 const v=db.lines[k]
 source=prepare(net(v.speaker));reader=prepare(net(v.reader))
 const order=[0,1,2].map(j=>probe(reader,6,0,j))
 inv=seq(6).map(i=>seq(6).find(j=>order[0][j]+2*order[1][j]+4*order[2][j]===i))
}
function translate(w){
 const candidates=ops.slice()
 let keep=candidates,turns=[]
 for(const [j,q]of ['L','R'].entries()){
  const val=p=>act(p[0],p[1],2*j)*4+act(p[0],p[1],2*j+1)
  const v=val([source,w])
  turns.push(q+' '+letters[v])
  keep=keep.filter(z=>val([reader,z])===v)
 }
 if(keep.length!==1)throw Error('Missing binding')
 return [keep[0],turns]
}
function openTrial(k,i,alter=false){
 link(k)
 const row=db.lines[k].commands[i],words=parse(row[0])
 const tag=(words.at(-1)>=25&&words.at(-1)<=32)?words.pop():0
 let start=row[1].split('').map(Number),n=words.length
 const pairs=words.map(translate),local=pairs.map(v=>v[0])
 const planes=seq(Math.ceil(Math.log2(n))).map(j=>probe(source,n,tag,j))
 const route=seq(6).map(j=>planes.reduce((z,a,k)=>z+(a[j]<<k),0))
 const old=inv.map(j=>local[route[j]])
 const expected=alter?shift(route):route
 const target=expected.map((w,j)=>act(source,words[w],start[j]))
 const basic=flat(infer(reader,parse(row[0]),start))
 const mapped=flat(infer(reader,tag?[...local,tag]:local,start))
 const base=flat(infer(reader,old,start))
 return {row,words,n,tag,pairs,local,start,planes:alter?planes.map(shift):planes,expected,native:spell(old),target:flat(target),basic,mapped,base}
}
function solve(t){
 const r=seq(6).fill(0)
 for(let b=0;b<t.planes.length;b++){
  const response=letters[parseInt(flat(t.planes[b]),2)-1]
  const bits=(letters.indexOf(response)+1).toString(2).padStart(6,'0')
  seq(6).forEach(j=>r[j]+=Number(bits[j])<<b)
 }
 const x=inv.map(j=>t.local[r[j]])
 return {route:flat(r),answer:flat(infer(reader,x,t.start)),cmd:spell(x)}
}
let line=null,source,reader,inv,ix=2,changed=false,trial,num=0,twin=2
function tile(s,i=-1){return '<b class="tile c'+i+'">'+s+'</b>'}
function reset(){
 trial=openTrial($('line').value,ix,changed);num=0
 $('jump').value=String(Math.floor(ix/84))
 const t=trial
 $('index').textContent=(ix+1)+' / 756'
 $('message').textContent=t.row[0]
 $('initial').textContent=flat(t.start)
 $('words').innerHTML=t.words.map((w,i)=>tile(abc[w],i)).join('')
 $('binding').textContent=t.pairs.map(([v,turns],j)=>abc[t.words[j]]+' → '+abc[v]+'   '+turns.join(' · ')).join('\n')
 $('raw').textContent=changed?t.base:t.basic
 $('before').textContent=changed?'Cached route':'Original reader'
 $('mapped').textContent=t.mapped
 $('target').textContent=t.target
 $('mappedRow').hidden=changed
 $('cost').textContent=changed?'Previously resolved words':(2*t.n)+' word exchanges before grammar'
 $('stable').setAttribute('aria-pressed',!changed)
 $('shifted').setAttribute('aria-pressed',changed)
 $('intro').textContent=changed?'The speaker moved every output one place to the right. Ask again to replace the cached rule.':'The reader has resolved the words. Ask which positions they control.'
 paint()
}
function paint(){
 const t=trial,done=num===t.planes.length
 $('ask').hidden=done
 $('ask').textContent='Ask '+(7+num)+'  →'
 $('sent').textContent=num+' / '+t.planes.length+' grammar exchanges · '+(2*num)+' tokens'
 $('log').innerHTML=t.planes.map((bits,j)=>{
  const known=j<num
  return '<div class="flow"><b>'+(7+j)+'</b><span>→</span><b>'+(known?letters[parseInt(flat(bits),2)-1]:'?')+'</b><span>↦</span><div class="six">'+bits.map(v=>tile(known?v:'·')).join('')+'</div></div>'
 }).join('')
 $('route').innerHTML=seq(6).map(j=>{
  const possible=seq(t.n).filter(i=>t.planes.slice(0,num).every((a,b)=>a[j]===((i>>b)&1)))
  return possible.length===1?tile(abc[t.words[possible[0]]],possible[0]):tile('?')
 }).join('')
 $('result').textContent=done?solve(t).answer:'······'
 $('result').className=done&&solve(t).answer===t.target?'pass':''
 $('details').textContent=done?'The reader ran '+solve(t).cmd+' in its own grammar.':'Each reply marks a group of output positions.'
}
function qa(){
 const key=$('precision').value,kind=$('format').value,model=db.models[key]
 if(!model)return
 const s=model.summary[kind]
 $('qid').textContent=(twin+1)+' / 72'
 $('qprompt').textContent=flat(db.twins[twin*2][0].split('').map(v=>v+' ')).trim()
 $('qsummary').textContent=s.correct+' / 144 exact commands · '+s.pairs+' / 72 pairs correct'
 $('follow').hidden=twin>=54
 if(twin<54)$('chats').innerHTML=[2*twin,2*twin+1].map((j,i)=>{
  const [outcome,qs]=db.online[j],a=Object.fromEntries(db.twins[j][3]),used=new Set()
  const transcript=qs.map(q=>{
    if(q==='0')return '0'
    if(used.has(q)||!(q in a))return q+' ×'
    used.add(q)
    return q+' → '+a[q]
  }).join('  /  ')
  const label={complete:'Complete',early:'Early stop',invalid:'Invalid request'}[outcome]
  return '<div class="block space"><span class="mono">'+(i?'B':'A')+' &nbsp; '+transcript+'</span><b class="'+(outcome==='complete'?'pass':'fail')+'">'+label+'</b></div>'
 }).join('')
 $('qdecision').textContent=model.summary.ask.perfect_dialogues+' of 144 question sequences were fully correct. Responses below use supplied replies.'
 $('twins').innerHTML=[2*twin,2*twin+1].map((j,i)=>{
  const [values,route,target,turns]=db.twins[j],pred=model[kind][j]
  const msg=kind==='compact'?turns.map(a=>a.join('')).join(' '):kind==='route'?route:kind==='blind'?'Withheld':turns.map(([q,a])=>q+'='+(letters.indexOf(a)+1).toString(2).padStart(6,'0')).join(' ')
  return '<section class="panel"><div class="sub">Command '+(i?'B':'A')+'</div><p class="code">'+msg+'</p><div class="space">Target <code>'+target+'</code></div><div class="space">Qwen <code class="'+(pred===target?'pass':'fail')+'">'+pred+'</code></div></section>'
 }).join('')
}
for(const k of Object.keys(db.lines))$('line').add(new Option(k,k))
for(const tag of Object.keys(db.models))$('precision').add(new Option(tag==='q4'?'Q4_K_M':'Q8_0',tag))
$('line').onchange=reset
$('next').onclick=()=>{ix=(ix+1)%756;reset()}
$('prev').onclick=()=>{ix=(ix+755)%756;reset()}
$('jump').onchange=()=>{ix=84*Number($('jump').value);reset()}
$('again').onclick=reset
$('ask').onclick=()=>{num++;paint()}
$('stable').onclick=()=>{changed=false;reset()}
$('shifted').onclick=()=>{changed=true;reset()}
function show(q){
 $('historical').hidden=q;$('llm').hidden=!q
 $('vmv').setAttribute('aria-pressed',!q);$('qwen').setAttribute('aria-pressed',q)
}
$('qwen').onclick=()=>show(true);$('vmv').onclick=()=>show(false)
$('qnext').onclick=()=>{twin=(twin+1)%72;qa()}
$('qprev').onclick=()=>{twin=(twin+71)%72;qa()}
$('precision').onchange=$('format').onchange=qa
reset();qa()
