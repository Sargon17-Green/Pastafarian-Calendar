'use strict';
// QA aritmetikala. La oraklo BigInt ne aparas en la programo Logo.
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const [mode,dir]=process.argv.slice(2);
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
const sha=a=>crypto.createHash('sha256').update(a).digest('hex');
assert.equal(sha(read('bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
function bi(n){
  const v=[];let x=n;
  do {v.push(x%10000n);x/=10000n;}while(x);
  return '['+(n===0n?'0':'1')+' ['+v.join(' ')+']]';
}
let src='load "'+dir+'/bi-optimized.logo\nload "qa/logo_weave_factor_pack_v3.logo\n',out='',count=0;
function test(a,b){
  const tag='FX_'+(++count);
  src+='print (sentence ['+tag+'] (list (qa.fx.mul '+bi(a)+' '+bi(b)+')))\n';
  out+=tag+' '+bi(a*b)+'\n';
}
const edge=[0n,1n,2n,99n,100n,9999n,10000n,999999n,1000000n,99999999n,100000000n,10n**12n-1n,10n**12n,10n**16n+1n];
for(const a of edge)for(const b of edge)test(a,b);
let seed=7919n;
function random(n){let a=0n;for(let j=0;j<n;j++){seed=seed*48271n%2147483647n;a=a*10000n+seed%10000n;}return a;}
for(let i=1;i<=48;i++)test(random(i*2),random(49-i));
test(10n**3390n-1n,10n**3375n-1n);
test(random(1620),random(71));
test(10n**6765n-1n,10n**6765n-1n);
src+='print [FX_FIN]\nbye\n';out+='FX_FIN\n';
if(mode==='preti')fs.writeFileSync(dir+'/walk.logo',src);
else {
  assert.equal(mode,'kontrolo');
  assert.equal(sha(read('walk.logo')),sha(src));
  const a=read('walk.log');
  if(sha(a)!==sha(out)){
    const b=out.split('\n'),got=a.split('\n'),i=b.findIndex((x,j)=>x!==got[j]);
    throw Error('poziciono '+(i+1)+' '+String(got[i]).slice(0,75));
  }
  const metrics=JSON.parse(read('walk.json'));
  assert(metrics.code===0&&metrics.va===2147483648&&metrics.rss>0&&metrics.rss<2097152&&metrics.wall>0&&metrics.wall<=180);
  console.log(JSON.stringify({count,raw:sha(a),metrics}));
  console.log('FX_MUL_PASIS');
}
