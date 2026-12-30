import {createInterface} from 'node:readline'
import {getEncoding} from 'js-tiktoken'
const tok=getEncoding('o200k_base')
const input=createInterface({input:process.stdin})
for await(const line of input){
 const rows=JSON.parse(line)
 console.log(JSON.stringify(rows.map(a=>a.reduce((n,m)=>n+tok.encode(m).length,0))))
}
