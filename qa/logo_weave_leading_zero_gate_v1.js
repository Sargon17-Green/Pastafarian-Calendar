'use strict';
// PC-BRANCH-LOGO-IDO | QR sen signo. QA izolita kontre BI e BigInt.
// La kalkulo ne vokas nr.choose.rank e ne povas aceptar ASK.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const [mode,dir]=process.argv.slice(2);
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
assert.equal(sha(read('bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
const log=read('diagnostic.log');
assert.equal(sha(log),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
function get(key){return log.split('\n').find(x=>x.startsWith('WX_ASK_'+key+' ')).match(/\[([0-9 ]+)\]/)[1].split(' ').reduceRight((n,x)=>n*10000n+BigInt(x),0n);}
function digits(n){const a=[];do{a.push(n%10000n);n/=10000n;}while(n);return '['+a.join(' ')+']';}
const d=get('TOTAL'),f=get('STREAM_FIRST'),M=(1n<<127n)-1n;
const step=BigInt(log.match(/^WX_ASK_STREAM_STEP (-?\d+)$/m)[1]);
let power=1n,wide=0n,places=0;
while(power<d){
  wide+=power*((f-1n+BigInt(places)*step+M)%M);
  power*=M;places++;
}
assert(wide+1n<=power-power%d&&wide%d+1n===get('RANK'));
let src='load "'+dir+'/bi-optimized.logo\nload "qa/logo_weave_leading_zero_v1.logo\n';
let want='',n=0,compares=0;
function run(a,b,also=true){
  const arg=digits(a)+' '+digits(b),tag='QR_'+(++n);
  src+='print (sentence ['+tag+'] (qa.fq.divmod '+arg+'))\n';
  const s=digits(a/b)+' '+digits(a%b);
  want+=tag+' '+s+'\n';
  if(also){
    src+='print (sentence [BI_'+n+'] (bi.mag.divmod '+arg+'))\n';
    want+='BI_'+n+' '+s+'\n';compares++;
  }
}
for(const den of [1n,2n,9999n,10000n,10001n,99999999n,100000000n,100000001n,123456789123n]){
  for(const a of new Set([0n,1n,den-1n,den,den+1n,den*9999n,den*10000n,den*10000n-1n,den*10000n+1n]))run(a,den);
}
let seed=127n;
function rand(){seed=48271n*seed%2147483647n;return seed;}
for(let j=0;j<24;j++)run(rand()*rand()*rand(),rand()*rand());
run(power,d,false);run(wide,d,false);
src+='print (sentence [QR_ZERO] (list (qa.fq.divmod [1] [0])))\nprint [QR_FIN]\nbye\n';
want+='QR_ZERO []\nQR_FIN\n';
if(mode==='preti')fs.writeFileSync(dir+'/walk.logo',src);
else{
  assert.equal(mode,'kontrolo');assert.equal(sha(read('walk.logo')),sha(src));
  const raw=read('walk.log');
  if(sha(raw)!==sha(want)){
    const a=raw.split('\n'),b=want.split('\n'),i=b.findIndex((x,j)=>a[j]!==x);
    throw Error('diferenco '+(i+1)+' '+String(a[i]).slice(0,70)+' / '+String(b[i]).slice(0,70));
  }
  const metrics=JSON.parse(read('walk.json'));
  assert(metrics.code===0&&metrics.wall>0&&metrics.wall<=180&&metrics.cpu>0&&metrics.va===2147483648&&metrics.rss>0&&metrics.rss<2097152);
  console.log(JSON.stringify({checks:n,original:compares,real:2,negative:1,places,
    rank:sha(String(wide%d+1n)),metrics,driver:sha(src),log:sha(want)}));
  console.log('QR_PASIS');
}
