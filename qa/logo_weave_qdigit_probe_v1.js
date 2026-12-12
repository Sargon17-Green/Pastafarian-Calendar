'use strict';
// PC-BRANCH-LOGO-IDO | Kosto di la normala divido en nr.choose.rank.
// Nula redefino. Nur reala prefixi dil du potenco-rilata numeratoroj.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const [op,dir]=process.argv.slice(2);
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const log=read('diagnostic.log');
assert.equal(sha(log),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
assert.equal(sha(read('bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
function val(key){
 return log.split('\n').find(x=>x.startsWith('WX_ASK_'+key+' ')).match(/\[([0-9 ]+)\]/)[1].split(' ').reduceRight((n,x)=>n*10000n+BigInt(x),0n);
}
function digits(n){const a=[];do{a.push(n%10000n);n/=10000n;}while(n);return a;}
const list=a=>'['+a.join(' ')+']';
const d=val('TOTAL'),first=val('STREAM_FIRST'),M=(1n<<127n)-1n;
const step=BigInt(log.match(/^WX_ASK_STREAM_STEP (-?\d+)$/m)[1]);
let power=1n,wide=0n,places=0;
while(power<d){
  wide+=power*((first-1n+BigInt(places)*step+M)%M);
  power*=M;places++;
}
assert(wide+1n<=power-power%d);
assert.equal(1n+wide%d,val('RANK'));
const den=digits(d);
let hi=9999,positive=0;while(hi>0){hi=Math.floor((hi+1)/2)-1;positive++;}
let src='load "'+dir+'/bi-optimized.logo\nmake "den '+list(den)+'\n',want='',n=0,zeros=0;
for(const x of [power,wide]){
  const a=digits(x);
  zeros+=Math.min(a.length,den.length-1);
  for(const k of [1,Math.floor(den.length/2),den.length-1]){
    const rem=a.slice(-k),tag='FQ_'+(++n);
    src+='print (sentence ['+tag+'] (bi.mag.qdigit '+list(rem)+' :den))\n';
    want+=tag+' 0 '+list(rem)+'\n';
  }
}
src+='print [FQ_FIN]\nbye\n';want+='FQ_FIN\n';
if(op==='preti')fs.writeFileSync(dir+'/walk.logo',src);
else{
  assert.equal(op,'kontrolo');assert.equal(sha(read('walk.logo')),sha(src));
  assert.equal(sha(read('walk.log')),sha(want));
  const metrics=JSON.parse(read('walk.json'));
  assert(metrics.code===0&&metrics.wall>0&&metrics.wall<=180&&metrics.cpu>0&&metrics.va===2147483648&&metrics.rss>0&&metrics.rss<2097152);
  console.log(JSON.stringify({places,den:den.length,zeros,positive,terms:zeros*positive*den.length,
    checks:n,metrics,driver:sha(src),log:sha(want)}));
  console.log('FQ_PASIS');
}
