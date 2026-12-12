'use strict';
// PC-BRANCH-LOGO-IDO | Maximumo 5778. Transiro pos 47 aperturi.
// La 47 bloki per re-kalkulo di la nombro pos singla selekto.
// Komparez la du extremi di singla bloko e la inversa intervalo.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const {setupOracle}=require('./logo_weave_tail_oracle_v1.js');
const [mode,d]=process.argv.slice(2);
assert(/^[a-zA-Z0-9_-]+$/.test(d));
const read=p=>fs.readFileSync(d+'/'+p,'utf8');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
assert.equal(sha(read('bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
const v=Array(46).fill(123).concat(120),r=v.map(x=>x-1);
assert.equal(v.reduce((a,b)=>a+b,0),5778);
const k=v.length;
const list=a=>'['+a.join(' ')+']';
function bi(n){
  const a=[];assert(n>0n);
  while(n){a.push(n%10000n);n/=10000n;}
  return '[1 '+list(a)+']';
}
const count=setupOracle(v),total=count(r,k);
assert.equal(countResidual(r,k),total);
let limit=Array(47).fill(123);
limit[46]=121;
let src='load "'+d+'/bi-optimized.logo\nload "qa/logo_weave_factor_walk_v1.logo\nload "qa/logo_weave_open_tail_v1.logo\n';
src+='make "v '+list(r)+'\nmake "total '+bi(total)+'\n';
src+='print (sentence [FC_5778] (qa.fw.valid '+list(v)+'))\nprint (sentence [FC_5779] (qa.fw.valid '+list(limit)+'))\n';
let want='FC_5778 true\nFC_5779 false\n',index=1n,checked=0,dp=0;
src+=`to fc.extrema :j :lo :size
  localmake "x qa.ft.walk :v :total :lo "true 1
  if not (equalp :x (list (list :j) (bi.small 1) :size)) [output "false]
  localmake "hi bi.sub (bi.add :lo :size) (bi.small 1)
  make "x qa.ft.walk :v :total :hi "true 1
  if not (equalp :x (list (list :j) :size :size)) [output "false]
  make "x qa.ft.walk :v :total (list :j) "false 1
  output equalp :x (list (list :j) :lo :size)
end
`;
for(let i=0;i<k;i++){
  const a=r.slice();a[i]--;
  const n=count(a,k);assert(n>=2n);
  if([0,34,35,36,37,46].includes(i)){
    assert.equal(countResidual(a,k),n);dp++;
  }
  const tag='FC_'+(i+1);
  src+='print (sentence ['+tag+'] (fc.extrema '+(i+1)+' '+bi(index)+' '+bi(n)+'))\n';
  want+=tag+' true\n';checked+=3;
  index+=n;
}
assert.equal(index,total+1n);
src+='print [FC_FIN]\nbye\n';want+='FC_FIN\n';
if(mode==='preti')fs.writeFileSync(d+'/walk.logo',src,{flag:'wx'});
else{
  assert.equal(mode,'kontrolo');
  assert.equal(sha(read('walk.logo')),sha(src));assert.equal(sha(read('walk.log')),sha(want));
  const m=JSON.parse(read('walk.json'));
  assert(m.code===0&&m.wall>0&&m.wall<=180&&m.cpu>0&&m.va===2147483648&&m.rss>0&&m.rss<2097152);
  console.log(JSON.stringify({length:5778,remaining:r.reduce((a,b)=>a+b,0),digits:String(total).length,
    blocks:k,checked,dp,domain:2,metrics:m,driver:sha(src),log:sha(want)}));
  console.log('FC_PASIS');
}
