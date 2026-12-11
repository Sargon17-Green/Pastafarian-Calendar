// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፍጹም መዝገበ ሕዋሳት፤ አኮ ሙሉ Native ሩጫ።
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const bytes=z=>z===0n?0:Math.ceil(z.toString(16).length/2);
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const native=JSON.parse(fs.readFileSync(process.argv[2]));
assert.equal(native.result,'PASS');assert.equal(native.multiplyPairs,65536);
assert.deepEqual(native.quarterSquareRoutineT,[152,156]);
for(const [name,digest] of Object.entries(native.sourceSHA256))assert.equal(sha(fs.readFileSync(path.join(root,name))),digest);
const L=[...Array(46).fill(123),120],v=L.map(x=>x-1),y=[0];for(const x of v)y.push(y.at(-1)+x);
const checkpoint=2900,budget=8426880000;
function prefix(){
 const B=Array(L.length).fill(0n);let a=L.length-1,cells=0;
 const scale=(z,n,d)=>{const q=z*BigInt(n);assert.equal(q%BigInt(d),0n);return q/BigInt(d)};
 for(let d=y.at(-2);d>=checkpoint;d--){
  while(a&&y[a-1]>=d)a--;const b=y[a]-d||v[a];
  for(let j=L.length-1;j>=a;j--){
   const x=y[j]-d;B[j]=j===L.length-1?(x===0?1n:scale(B[j],x+v[j],b)):
     (x===0?0n:scale(B[j],x,b))+scale(B[j+1],v[j],x+v[j]);cells++;
  }
 }
 return {B,cells};
}
const original=fs.readFileSync(path.join(__dirname,'sm83_v32_pair_diagonal_qa.js'),'utf8');
let src=original;
function replace(a,b){assert.equal(src.split(a).length-1,1);src=src.replace(a,b)}
replace('function sweep(S,L,bits){','function sweep(S,L,bits,initial=null,startD=null,observe=()=>{}){');
replace('B=Array(m).fill(0n);','B=initial?initial.slice():Array(m).fill(0n);');
replace('for(let d=m?y[m-1]:-1;d>=0;d-=2){','for(let d=m?(startD===null?y[m-1]:startD):-1;d>=0;d-=2){');
replace('p1=step(p,z);','p1=step(p,z);observe(p,z,p1,null,d,j,1);');
replace('const p2=step(p,z,p1);','const p2=step(p,z,p1);observe(p,z,p2,p1,d-1,j,2);');
const loaded={exports:{}};const fake=n=>require(n);fake.main={};
const pair=new Function('require','module',src+'\nreturn module.exports;')(fake,loaded);
const exact=require('./sm83_v32_diagonal_qa.js').seed(0,L),pre=prefix(),rows=[];
for(const bits of [7927,7949,7993,8009]){
 const M=(1n<<BigInt(bits))-1n,W=Math.ceil(bits/8),digest=crypto.createHash('sha256'),seen=new Set();
 const s={bits,cells:0,constantCells:0,terms:0,inputBytes:0,quarterProductsPruned:0,
   maxCoefficient:0,maxDenominator:0,maxDenominatorProduct:0,maxAbsLift:0,
   maxNumeratorCarryBound:0,over16BitCoefficientTerms:0,over16BitDenominatorCells:0,
   over32BitPairedDenominatorProducts:0,coefficientBits:{},denominatorBits:{},nativeFixedDigitCalls:0};
 function observe(p,z,r,prior,d,j,stage){
  assert(!seen.has(d+':'+j));seen.add(d+':'+j);s.cells++;
  if(!p.raw.length)s.constantCells++;
  let coeffsum=0n;const terms=[];
  for(const [i,n] of p.raw){
   assert(n>0n&&z[i]>=0n&&z[i]<M);const width=bytes(z[i]);let q=n,nonzero=0;
   while(q){nonzero+=(q&255n)!==0n;q>>=8n}
   const c=Number(n),cb=n.toString(2).length;
   s.terms++;s.inputBytes+=width;s.maxCoefficient=Math.max(s.maxCoefficient,c);
   s.coefficientBits[cb]=(s.coefficientBits[cb]||0)+1;
   s.over16BitCoefficientTerms+=c>65535;
   // መንገደ identity ይኅልፍ፤ ዜሮ limbs ይኅልፉ በወሰነ ታሕታይ ባሕቲቱ።
   const products=c===1?0:width*nonzero;s.quarterProductsPruned+=products;coeffsum+=n;
   terms.push({i,coefficient:c,width,nonzeroCoefficientBytes:nonzero,quarterProducts:products,
     operandSHA256:sha(z[i].toString(16))});
  }
  const absLift=r.t<0n?-r.t:r.t;
  const bound=coeffsum+absLift;
  s.maxAbsLift=Math.max(s.maxAbsLift,Number(absLift));
  s.maxNumeratorCarryBound=Math.max(s.maxNumeratorCarryBound,Number(bound));
  s.maxDenominator=Math.max(s.maxDenominator,p.D);s.over16BitDenominatorCells+=p.D>65535;
  const db=BigInt(p.D).toString(2).length;s.denominatorBits[db]=(s.denominatorBits[db]||0)+1;
  if(prior){const pp=prior.D*BigInt(p.D);s.maxDenominatorProduct=Math.max(s.maxDenominatorProduct,Number(pp));s.over32BitPairedDenominatorProducts+=pp>0xffffffffn;}
  assert(s.maxCoefficient<(1<<25));assert(absLift<(1n<<26n));assert(bound<(1n<<27n));
  assert.equal(r.q,(z.reduce((a,x,i)=>a+x*(p.raw.find(t=>t[0]===i)?.[1]??0n),0n)*
    inverse(BigInt(p.D),M))%M);
  if(p.raw.length)s.nativeFixedDigitCalls+=W+5;
  digest.update(JSON.stringify({d,j,stage,D:p.D,lift:r.t.toString(),terms,
    outputWidth:bytes(r.q),outputSHA256:sha(r.q.toString(16))})+'\n');
 }
 const r=pair.sweep(0,L,bits,pre.B.map(z=>z%M),checkpoint-1,observe);
 assert.equal(r.N,exact.N%M);assert.equal(s.cells,r.cells);
 let expected=0;for(let d=checkpoint-1;d>=0;d--)for(let j=0;j<v.length;j++){
  const a=y.findIndex((x,i)=>i<v.length&&((i===0&&d===0)||(i>0&&x>=d&&y[i-1]<d)));
  if(j>=a){assert(seen.has(d+':'+j));expected++}
 }
 assert.equal(s.cells,expected);
 rows.push({...s,orderedTraceSHA256:digest.digest('hex'),pairedResidueChecks:r.checks,
   quarterMultiplyOnlyLowerT:s.quarterProductsPruned*152,
   nativeFixedMultiplyOnlyLowerT:s.nativeFixedDigitCalls*12*152,
   countEqual:true,trafficModelT:r.idealT});
}
function inverse(a,m){let r=m,s=a,x=0n,z=1n;while(s){const q=r/s;[r,s]=[s,r-q*s];[x,z]=[z,x-q*z]}assert.equal(r,1n);return (x%m+m)%m}
const products=rows.reduce((s,r)=>s+r.quarterProductsPruned,0),lower=products*152;
const result={schema:'sm83-v32-fused-digit-schedule-v1',projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',
 result:'PASS',sourceSHA:native.sourceSHA,sourceSHA256:{
  'tests/sm83_v32_pair_diagonal_qa.js':sha(original),
  'tests/sm83_v32_diagonal_qa.js':sha(fs.readFileSync(path.join(__dirname,'sm83_v32_diagonal_qa.js'))),
  'tests/sm83_v32_fused_digit_schedule_qa.js':sha(fs.readFileSync(__filename))},
 nativeEvidenceSHA256:sha(fs.readFileSync(process.argv[2])),nativeROM:native.romSHA256,
 S:0,lengths:L,checkpointD:checkpoint,firstModularDiagonal:checkpoint-1,prefixCells:pre.cells,
 rows,quarterProductsPruned:products,quarterMultiplyOnlyLowerT:lower,budgetT:budget,
 quarterSquareCandidateFitsBudget:lower<=budget,nativeFullCountExecuted:false,
 scope:'EXACT_PAIRED_SCHEDULE_L5778_CHECKPOINT2900_QUARTER_SQUARE_CANDIDATE_ONLY',
 exclusions:['PREFIX','CRT','QUOTIENT','LIFT','METADATA','INPUT_OUTPUT','BANKS','LEASE','SCRUB','RANK_UNRANK'],
 next:'DIVISION_FREE_NORMALIZATION_FEASIBILITY'};
assert(lower>budget);fs.writeFileSync(process.argv[3],JSON.stringify(result,null,2)+'\n');
const out=path.dirname(process.argv[3]),names=[];
for(const name of Object.keys(result.sourceSHA256)){
 const target=path.basename(name);fs.copyFileSync(path.join(root,name),path.join(out,target));names.push(target);
}
names.push(path.basename(process.argv[3]));
fs.appendFileSync(path.join(out,'SHA256SUMS'),names.map(n=>sha(fs.readFileSync(path.join(out,n)))+'  '+n+'\n').join(''));
console.log('HOST_V32_FUSED_DIGIT_SCHEDULE=PASS '+JSON.stringify({cells:rows.map(r=>r.cells),products,lower,budget,maxCoefficient:Math.max(...rows.map(r=>r.maxCoefficient)),maxD:Math.max(...rows.map(r=>r.maxDenominator)),maxPairD:Math.max(...rows.map(r=>r.maxDenominatorProduct))}));
