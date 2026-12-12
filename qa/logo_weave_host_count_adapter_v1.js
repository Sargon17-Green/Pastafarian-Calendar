'use strict';
// PC-BRANCH-LOGO-IDO | QA. Lasar la kontroli dil ASK-analizilo senchanja.
// Por la lexikografiala trairo uzar la sendependa oraklo de la sufixo.
// La originala countResidual restas por la komenca totalo e por kontroli.
// Ca programo nultempe deklaras ke Native ASK pasis.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const [source,destination] = process.argv.slice(2);
const dir = path.resolve(destination);
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const blob=x=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(x)+'\0').update(x).digest('hex');
const pins={
  'ask_gate':'0cde59bc807585c02be97f7f5e993ee2becd8337',
  'lexicographic_extrema_v2':'59589648799b46a7cb7c5c70a8bed88a16217906',
  'lexicographic_rank_v1':'77146728042836ecffa3168334fb072b09fc87a4',
  'residual_rolling_count_v1':'b573d3fe57a5041b515d5ab041bda00032350153',
  'tail_oracle_v1':'855f7409e733e33606d1fd6499ed8bd1ff0c6aa5'
};
const data=fs.readFileSync(source,'utf8');
assert.equal(sha(data),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
const v=data.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number);
function bi(key){
  const s=data.split('\n').find(x=>x.startsWith('WX_ASK_'+key+' '));
  return s.match(/\[([0-9 ]+)\]/)[1].split(' ').reduceRight((a,x)=>10000n*a+BigInt(x),0n);
}
const original="const {countResidual:count}=require('./logo_weave_residual_rolling_count_v1.js');";
const changed="const {setupOracle}=require('./logo_weave_tail_oracle_v1.js');\nlet prepared;\nfunction count(r,o){if(!prepared)prepared=setupOracle(ANCHOR);return prepared(r,o);}";
assert(!fs.existsSync(dir),'Uzez nova izolita dosieruyo');
fs.mkdirSync(dir,{recursive:true});
for(const [key,id] of Object.entries(pins)){
  const name='logo_weave_'+key+'.js';
  let body=fs.readFileSync(path.join(__dirname,name),'utf8');
  assert.equal(blob(body),id);
  if(key==='lexicographic_extrema_v2'){
    assert.equal(body.split(original).length,2);
    body=body.replace(original,changed);
    assert.equal(blob(body.replace(changed,original)),id);
  }
  fs.writeFileSync(path.join(dir,name),body,{flag:'wx'});
}
const {countResidual}=require(path.join(dir,'logo_weave_residual_rolling_count_v1.js'));
const {fastRank,fastUnrank}=require(path.join(dir,'logo_weave_lexicographic_extrema_v2.js'));
const {valid}=require(path.join(dir,'logo_weave_lexicographic_rank_v1.js'));
const q=bi('RANK'),N=bi('TOTAL');
assert.equal(countResidual(v,0),N);
const w=fastUnrank(v,q);
assert.equal(w.length,4244);
assert(valid(v,w));
assert.equal(fastRank(v,w),q);
const compare=require('./logo_weave_factor_host_v1.js').setup(v);
assert.deepEqual(compare.unrank(q),w);
assert.equal(compare.rank(w),q);
for(const y of [0n,N+1n])assert.throws(()=>fastUnrank(v,y));
assert.throws(()=>fastRank(v,w.slice(1)));
assert.throws(()=>fastRank(v,[1,...w.slice(1)]));
const hashes={};
for(const x of Object.keys(pins)){
  const file='logo_weave_'+x+'.js';
  hashes[file]=blob(fs.readFileSync(path.join(dir,file),'utf8'));
}
console.log(JSON.stringify({length:w.length,rank:sha(String(q)),word:sha(w.join(',')),negative:4,hashes}));
console.log('ORAKLO_HOST_PASIS');
