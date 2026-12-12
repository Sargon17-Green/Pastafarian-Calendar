'use strict';
// PC-BRANCH-LOGO-IDO | QA izolita. La generita Logo-programo ricevas
// nur v, q por desrango, e v, w por rango. La oraklo restas en host.
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const {countResidual} = require('./logo_weave_residual_rolling_count_v1.js');
const [mode,d] = process.argv.slice(2);
const sha = s=>crypto.createHash('sha256').update(s).digest('hex');
const list = a=>'['+a.join(' ')+']';
function bi(n) {
  assert(n>0n);
  const a=[];
  while(n){a.push(n%10000n);n/=10000n;}
  return '[1 '+list(a)+']';
}
const read = name=>fs.readFileSync(d+'/'+name,'utf8');
assert.equal(sha(read('bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
let src='load "'+d+'/bi-optimized.logo\nload "qa/logo_weave_factor_walk_v1.logo\n';
let expected='',id=0,vectors=0,ranks=0,negative=0;
function check(expression,want){
  const tag='FW_'+(++id);
  src+='print (sentence ['+tag+'] (list ('+expression+')))\n';
  expected+=tag+' '+want+'\n';
}
// Desrango per rekursiva nombrado sen G, W o frata blok-algebro.
function decode(v,q,counter){
  let r=v.slice(),o=0,w=[];
  while(r.some(Boolean)){
    const c=r.findIndex(Boolean);
    let found=false;
    for(let j=c;j<=o&&j<r.length;j++){
      if(!r[j]||(r[j]===1&&j!==c))continue;
      const a=r.slice();a[j]--;
      const b=counter(a,Math.max(o,j+1));
      if(q<=b){r=a;o=Math.max(o,j+1);w.push(j+1);found=true;break;}
      q-=b;
    }
    assert(found);
  }
  assert.equal(q,1n);
  return w;
}
function test(v,wide=false){
  const memo=new Map();
  function count(r,o) {
    const key=r.join(',')+':'+o;
    if(memo.has(key))return memo.get(key);
    const c=r.findIndex(Boolean);
    if(c<0)return 1n;
    let n=0n;
    for(let j=c;j<=o&&j<r.length;j++)if(r[j]&&(r[j]>1||c===j)){
      const a=r.slice();a[j]--; n+=count(a,Math.max(o,j+1));
    }
    memo.set(key,n);return n;
  }
  const counter=wide?countResidual:count,N=counter(v,0);
  src+='make "v '+list(v)+'\nmake "g qa.fw.start :v\n';
  check('first :g',bi(N));
  const qs=wide?[1n,N/7n,N/2n+1n,N-1n,N]:[1n,(N+1n)/2n,N];
  for(const q of new Set(qs)){
    const w=decode(v,q,counter);
    check('qa.fw.walk :v :g '+bi(q)+' "true',list(w));
    check('qa.fw.walk :v :g '+list(w)+' "false',bi(q));
    ranks++;
  }
  vectors++;
}
function gen(a,k){if(!k)return test(a);for(let x=1;x<=4;x++)gen(a.concat(x),k-1);}
for(let k=1;k<=4;k++)gen([],k);
assert.equal(ranks,868);
for(const v of [[4,6,7,4,5],[6,5,4,8,5,4],[1,7,2,8,3,1,4,6],[10,12,8,6,5,4]])test(v,true);
for(const x of [
  'qa.fw.start []','qa.fw.start [0 3]','qa.fw.start [4 124]','qa.fw.start [1.5 2]',
  'qa.fw.start '+list(Array(48).fill(1)),'qa.fw.start '+list(Array(47).fill(123)),
  'qa.fw.unrank [2 2] [0 [0]]','qa.fw.unrank [2 2] [1 [3]]',
  'qa.fw.unrank [2 2] [1 [1 0]]','qa.fw.unrank [2 2] [1 [10000]]',
  'qa.fw.rank [2 2] [2 1 1 2]','qa.fw.rank [2 2] [1 2 2 1]',
  'qa.fw.rank [2 2] [1 2 1]','qa.fw.rank [2 2] [1 2 1 3]',
  'qa.fw.rank [2 2] [1 1 1 2]','qa.fw.rank [2 2] [1 1 2 2.5]',
  'qa.fw.rank [2 2] [1 1 2 x]','qa.fw.walk [2 2] [] [1 [1]] "true'
]){check(x,'[]');negative++;}
src+='print [FW_FIN]\nbye\n';expected+='FW_FIN\n';
if(mode==='preti')fs.writeFileSync(d+'/walk.logo',src);
else if(mode==='kontrolo'){
  assert.equal(sha(read('walk.logo')),sha(src));
  const raw=read('walk.log');
  if(sha(raw)!==sha(expected)){
    const a=raw.split('\n'),b=expected.split('\n');
    const i=b.findIndex((x,i)=>a[i]!==x);
    throw Error(JSON.stringify({i,got:a[i],want:b[i]}));
  }
  const m=JSON.parse(read('walk.json'));
  assert(m.code===0&&m.wall>0&&m.wall<=2400&&m.cpu>0&&m.rss>0&&m.rss<2097152&&m.va===2147483648);
  console.log(JSON.stringify({vectors,ranks,negative,checks:id,log:sha(raw),metrics:m}));
  console.log('FW_MIKRA_PASIS');
}else throw Error('modo ne valida');
