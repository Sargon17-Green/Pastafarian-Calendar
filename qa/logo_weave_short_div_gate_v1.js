'use strict';
// PC-BRANCH-LOGO-IDO. Testi di magnitudi, inkluzive korekto e limiti.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const read=p=>fs.readFileSync(p,'utf8');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const orig=read('proof/bi-optimized.logo');
assert.equal(hash(orig),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
const diag=read('wf/diagnostic.log');
assert.equal(hash(diag),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
const M=(1n<<127n)-1n;
function val(tag){return diag.split('\n').find(s=>s.startsWith('WX_ASK_'+tag+' ')).match(/\[([0-9 ]+)\]/)[1].split(' ').reduceRight((x,y)=>x*10000n+BigInt(y),0n);}
const digits=n=>{const a=[];do{a.push(n%10000n);n/=10000n;}while(n);return '['+a.join(' ')+']';};
let s='load "proof/bi-optimized.logo\nload "qa/logo_weave_short_div_v1.logo\n',want='',checks=0,compare=0,corrections=0,clamps=0;
function add(n,d,also=false){
  checks++;
  const a=digits(n)+' '+digits(d),z=digits(n/d)+' '+digits(n%d);
  s+='print (sentence [FN_'+checks+'] (qa.fn.divmod '+a+'))\n';
  want+='FN_'+checks+' '+z+'\n';
  if(also){
    compare++;s+='print (sentence [OR_'+checks+'] (bi.mag.divmod '+a+'))\n';
    want+='OR_'+checks+' '+z+'\n';
  }
  let D=1n;while(d/D>=100000000n)D*=10000n;
  if(d>=10000n){
    let r=0n;
    for(const y of digits(n).slice(1,-1).split(' ').reverse()){
      r=r*10000n+BigInt(y);
      if(r>=d){
        let q=(r/D)/(d/D);
        if(q>9999n){clamps++;q=9999n;}
        if(q*d>r){q--;corrections++;}
        assert.equal(q,r/d);
      }
      r%=d;
    }
  }
}
for(const d of [1n,2n,720n,9999n,10000n,10001n,99999999n,100000000n,100009999n,109999999n,999999999999n,M-1n,M,M+1n]){
  for(const q of [0n,1n,2n,9998n,9999n,10000n,10001n])for(const r of new Set([0n,d-1n]))add(q*d+r,d,q===9999n||d<=10001n);
}
let seed=137n;
function rand(){seed=seed*48271n%2147483647n;return seed;}
for(let i=0;i<160;i++){
  const d=i%2===0?M:rand()*rand()*rand();
  const n=(rand()*rand()*rand()*rand())**2n;
  add(n,d,i<4);
}
const N=val('TOTAL'),f=val('STREAM_FIRST'),step=BigInt(diag.match(/^WX_ASK_STREAM_STEP (-?\d+)$/m)[1]);
let space=1n,wide=0n,j=0n;
while(space<N){wide+=space*((f-1n+j*step+M)%M);space*=M;j++;}
assert.equal(j,177n);assert.equal(wide%N+1n,val('RANK'));
add(space,N);add(wide,N);assert(corrections>0&&clamps>0);
s+='print (sentence [FN_NUL] (list (qa.fn.divmod [1] [0])))\nprint [FN_FIN]\nbye\n';
want+='FN_NUL []\nFN_FIN\n';
if(process.argv[2]==='preti')fs.writeFileSync('fn/walk.logo',s,{flag:'wx'});
else{
  assert.equal(process.argv[2],'kontrolo');assert.equal(read('fn/walk.logo'),s);
  const m=JSON.parse(read('fn/walk.json')),log=read('fn/walk.log');
  assert(m.code===0&&m.wall>0&&m.wall<=180&&m.cpu>0&&m.rss>0&&m.rss<2097152&&m.va===2147483648);
  assert.equal(hash(log),hash(want));assert.equal(log,want);
  console.log(JSON.stringify({checks,compare,corrections,clamps,negative:1,m,driver:hash(s),log:hash(log)}));
  console.log('FN_PASIS');
}
