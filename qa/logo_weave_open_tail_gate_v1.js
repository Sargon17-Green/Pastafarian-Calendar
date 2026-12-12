'use strict';
// PC-BRANCH-LOGO-IDO | QA di la sufixo pos aperto di omna etiketi.
// La du reala stati esas eniri dil izolita testo, ne cache di la desrango.
// Nula importo dil kandidato W/G. La oraklo nombras singla infanto aparte.
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {setupOracle}=require('./logo_weave_tail_oracle_v1.js');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const [mode,dir,kind]=process.argv.slice(2);
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const read=s=>fs.readFileSync(s,'utf8');
const list=a=>'['+a.join(' ')+']';
assert(/^[a-zA-Z0-9._/-]+$/.test(dir));
assert.equal(sha(read(dir+'/bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
function bi(n){
  assert(n>=0n);
  const x=[],sign=n?1:0;
  do{x.push(n%10000n);n/=10000n;}while(n);
  return '['+sign+' '+list(x)+']';
}
let src='load "'+dir+'/bi-optimized.logo\nload "qa/logo_weave_factor_walk_v1.logo\nload "qa/logo_weave_open_tail_v1.logo\n';
let want='',checks=0,ratios=0,pairs=0,negative=0;
const probes=[];
function check(expr,result){
  const tag='FT_'+(++checks);
  src+='print (sentence ['+tag+'] (list ('+expr+')))\n';
  want+=tag+' '+result+'\n';
}
function simulate(r,q,lim,count){
  let N=count(r),lo=1n,blocks=0;
  const w=[], initial=q;
  for(let i=0;i<lim;i++){
    const c=r.findIndex(Boolean);
    let sum=0n,n=0n,which=-1;
    for(let j=c;j<r.length;j++){
      if(j>c&&r[j]===1)continue;
      const a=r.slice();a[j]--;const x=count(a);sum+=x;blocks++;
      if(which<0){if(q<=x){which=j;n=x;}else{q-=x;lo+=x;}}
    }
    assert(sum===N&&which>=0&&q>=1n&&q<=n);
    w.push(which+1);r[which]--;N=n;
  }
  assert.equal(initial,lo+q-1n);
  return {w,q,N,lo,blocks};
}
function one(r,q,lim,count,pos){
  const total=count(r),x=simulate(r.slice(),q,lim,count);
  const call='qa.ft.walk '+list(r)+' '+bi(total)+' ';
  const w=list(x.w);
  if(kind==='plena'){
    assert.equal(pos,255);assert.equal(lim,3989);assert.equal(x.q,1n);assert.equal(x.N,1n);assert.equal(q,x.lo);
    src+='make "t '+call+bi(q)+' "true '+lim+'\n';
    check('sentence [] :t',list([w,bi(x.q),bi(x.N)]));
    check(call+'(first :t) "false '+lim,list([w,bi(q),bi(1n)]));
  } else {
  check(call+bi(q)+' "true '+lim, list([w,bi(x.q),bi(x.N)]));
  check(call+w+' "false '+lim, list([w,bi(x.lo),bi(x.N)]));
  }
  if(pos!==undefined)probes.push({pos,lim,blocks:x.blocks,
    n:sha(String(total)),q:sha(String(q)),word:sha(x.w.join(',')),size:sha(String(x.N)),rank:sha(String(x.q))});
  pairs++;
}
function small(){
  // Kontrolo di la transporto inter apudaj ciferi e dil skalo super 9000.
  src+=`to ft.check :x :a :b
  localmake "z qa.ft.from :x 900
  localmake "y qa.ft.from bi.zero 900
  if not (qa.ft.ratio :z :y :a :b) [output []]
  output qa.ft.to :y
end
`;
  let seed=1411n;
  const rand=()=>Number(seed=seed*48271n%2147483647n);
  const rows=[[1,1],[1,5778],[2,3],[109,113],[4128,4243],[4499,4501],[4500,4501],[5777,5778],[5768,5777]];
  for(let i=0;i<120;i++){const b=2+rand()%5777;rows.push([1+rand()%b,b]);}
  for(const [a,b] of rows){
    for(const m of [999999999999n,10n**48n-1n,10n**84n+BigInt(rand()),10n**BigInt(12*(2+rand()%20))-1n]){
      check('ft.check '+bi(m*BigInt(b))+' '+a+' '+b,bi(m*BigInt(a)));ratios++;
    }
  }
  const cache=new Map();
  function literal(r){
    const key=r.join(',');
    if(cache.has(key))return cache.get(key);
    const c=r.findIndex(Boolean);let n=c<0?1n:0n;
    for(let j=c;j>=0&&j<r.length;j++)if(j===c||r[j]>1){
      const a=r.slice();a[j]--;n+=literal(a);
    }
    cache.set(key,n);return n;
  }
  function gen(r,k){
    if(k){for(let m=1;m<=4;m++)gen(r.concat(m),k-1);return;}
    const N=literal(r);
    for(const q of new Set([1n,(N+1n)/2n,N]))one(r,q,r.reduce((s,x)=>s+x,0),literal);
  }
  for(let k=1;k<=4;k++)gen([],k);
  for(const expr of ['qa.ft.walk [0 1 0] [1 [1]] [1 [1]] "true 1',
    'qa.ft.walk [1 1] [1 [1]] [2] "false 1','qa.ft.walk [1 1] [1 [1]] [1 [2]] "true 1',
    'qa.ft.walk [1 1] [1 [1]] [0 [0]] "true 1','qa.ft.walk [0 1] [1 [1]] [1] "false 1',
    'qa.ft.walk [1 1] [1 [1]] [1 [1]] "true 3','ft.check [1 [1]] 1 2',
    'ft.check [1 [1]] 2 1','ft.check [1 [1]] 1 5779']){check(expr,'[]');negative++;}
}
function real(){
  const log=read(dir+'/diagnostic.log');
  assert.equal(sha(log),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
  const v=log.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number);
  let q=log.match(/^WX_ASK_RANK 1 \[([0-9 ]+)\]$/m)[1].split(' ').reduceRight((s,x)=>s*10000n+BigInt(x),0n);
  const count=setupOracle(v),r=v.slice();
  let o=0;
  for(let i=0;i<=4148;i++){
    if(i===255||i===4148){
      assert.equal(o,45);assert.equal(count(r,o),countResidual(r,o));
      if(i===255)assert.equal(sha(String(q)),'d9a2d996831ed37d129107b9aa66db3fcb3fc706bedf679aa294d0f75301d6aa');
      if(kind==='plena'){
        assert.equal(i,255);one(r,q,3989,a=>count(a,45),i);return;
      }
      one(r,q,i===255?32:96,a=>count(a,45),i);if(i===4148)break;
    }
    const c=r.findIndex(Boolean);
    let found=false;
    for(let j=c;j<r.length&&j<=o;j++){
      if(j>c&&r[j]===1)continue;
      const a=r.slice();a[j]--;
      const n=count(a,Math.max(o,j+1));
      if(q<=n){found=true;r[j]--;o=Math.max(o,j+1);break;}
      q-=n;
    }
    assert(found);
  }
  assert.equal(probes.length,2);
}
if(kind==='mikra')small();else{assert(['plena','reala'].includes(kind));real();}
src+='print [FT_FIN]\nbye\n';want+='FT_FIN\n';
if(mode==='preti')fs.writeFileSync(dir+'/walk.logo',src);
else{
  assert.equal(mode,'kontrolo');assert.equal(sha(read(dir+'/walk.logo')),sha(src));
  const raw=read(dir+'/walk.log');
  if(sha(raw)!==sha(want)){
    const a=raw.split('\n'),b=want.split('\n'),i=b.findIndex((x,j)=>x!==a[j]);
    throw Error('diferenco '+(i+1)+' '+String(a[i]).slice(0,60)+' / '+String(b[i]).slice(0,60));
  }
  const metrics=JSON.parse(read(dir+'/walk.json'));
  assert(metrics.code===0&&metrics.cpu>0&&metrics.wall>0&&metrics.wall<=(kind==='plena'?2400:180)&&metrics.rss>0&&metrics.rss<2097152&&metrics.va===2147483648);
  console.log(JSON.stringify({kind,checks,pairs,ratios,negative,probes,driver:sha(src),raw:sha(raw),metrics}));
  console.log('FT_PASIS');
}
