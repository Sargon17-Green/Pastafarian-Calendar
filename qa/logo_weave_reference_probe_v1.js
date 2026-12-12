'use strict';
// PC-BRANCH-LOGO-IDO | Mezurebla QA pri nr.choose.rank kun privata BI-kopio.
// La oraklo Logo restas senchanja. Nula uzo dil 24-aserta pordego.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const [mode,dir]=process.argv.slice(2);
assert(/^[a-zA-Z0-9_-]+$/.test(dir));
const read=s=>fs.readFileSync(s,'utf8');
const hash=(s,a='sha256')=>crypto.createHash(a).update(s).digest('hex');
const blob=s=>hash('blob '+Buffer.byteLength(s)+'\0'+s,'sha1');
const base=read(dir+'/bi-optimized.logo'), log=read(dir+'/diagnostic.log');
assert.equal(hash(base),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
assert.equal(hash(log),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
assert.equal(blob(read('test/normative_reference.logo')),'1c6665771bcb1b1ebec5ee0be0b861bb1c3cf376');
assert.equal(hash(read('qa/logo_weave_leading_zero_v1.logo')),'0affd7761ff1592dcb1b7f4d3ae4436b9060a0b40237668a921412c3d2741c81');
// Nur un loko en bi.divmod.floor. La ordinara divido restas disponebla.
const original='localmake "raw bi.mag.divmod bi.digits bi.abs :a bi.digits :d';
const changed='localmake "raw qa.fq.divmod bi.digits bi.abs :a bi.digits :d';
assert.equal(base.split(original).length,2);
const copy=base.replace(original,changed);
assert.equal(copy.replace(changed,original),base);
function parse(key){
  const line=log.split('\n').find(x=>x.startsWith('WX_ASK_'+key+' '));
  return line.match(/\[([0-9 ]+)\]/)[1].split(' ').reduceRight((n,x)=>n*10000n+BigInt(x),0n);
}
function bi(n){
  const a=[];assert(n>0n);
  while(n){a.push(n%10000n);n/=10000n;}
  return '[1 ['+a.join(' ')+']]';
}
const M=(1n<<127n)-1n, N=parse('TOTAL'), q=parse('RANK');
const step=BigInt(log.match(/^WX_ASK_STREAM_STEP (-?\d+)$/m)[1]);
let src='load "qa/logo_weave_leading_zero_v1.logo\nload "'+dir+'/kopio.logo\nload "test/normative_reference.logo\n';
let want='',cases=0,summary=[];
function one(f,s,n){
  let space=1n,raw=0n,k=0n;
  do {
    const digit=(f-1n+s*k+M)%M;
    raw+=digit*space;
    space*=M;k++;
  }while(space<n);
  const reject=raw>=space-space%n;
  const rank=reject?(s===1n?1n:n):1n+raw%n;
  const tag='FR_'+(++cases);
  src+='print ['+tag+'_KOMENCO]\nprint (sentence ['+tag+'] (nr.choose.rank ['+bi(f)+' '+s+'] '+bi(n)+'))\n';
  want+=tag+'_KOMENCO\n'+tag+' '+bi(rank).slice(1,-1)+'\n';
  summary.push([Number(k),Number(s),reject]);
  return rank;
}
one(M,1n,4n);one(M-2n,-1n,4n);one(17n,1n,M);
one(M-1n,1n,M*M-2n);one(1n,-1n,M*M-M);one(2n,-1n,M+1n);
assert.equal(one(parse('STREAM_FIRST'),step,N),q);
assert.deepEqual(summary,[[1,1,true],[1,-1,true],[1,1,false],[2,1,true],[2,-1,true],[2,-1,false],[177,-1,false]]);
src+='print [FR_FIN]\nbye\n';want+='FR_FIN\n';
if(mode==='preti'){
  fs.writeFileSync(dir+'/kopio.logo',copy,{flag:'wx'});
  fs.writeFileSync(dir+'/walk.logo',src,{flag:'wx'});
}else{
  assert.equal(mode,'kontrolo');
  assert.equal(hash(read(dir+'/kopio.logo')),hash(copy));
  assert.equal(hash(read(dir+'/walk.logo')),hash(src));
  const raw=read(dir+'/walk.log');
  assert.equal(hash(raw),hash(want));
  const metrics=JSON.parse(read(dir+'/walk.json'));
  assert(metrics.code===0&&metrics.wall>0&&metrics.wall<=600&&metrics.cpu>0&&metrics.va===2147483648&&metrics.rss>0&&metrics.rss<2097152);
  console.log(JSON.stringify({cases,summary,rank:hash(String(q)),metrics,overlay:hash(copy),driver:hash(src),log:hash(raw)}));
  console.log('FR_PASIS');
}
