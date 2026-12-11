// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ዘእንበለ ዐቢይ division ዘfrontier፤ አኮ Native።
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const bytes=n=>n===0n?0:Math.ceil(n.toString(16).length/2),sum=a=>a.reduce((s,n)=>s+n,0);
const primes=[];for(let n=2;n<=5778;n++)if(primes.every(p=>p*p>n||n%p))primes.push(n);
function fresh(){return {coefficientCalls:0,smallDivisions:0,coefficientMultiplies:0,coefficientPairs:0,
  wideMultiplies:0,widePairs:0,wideAdds:0,wideAddBytes:0,wideSubtracts:0,wideSubtractBytes:0,
  frontierPeak:0,aliasAdjustedFrontierPeak:0,frontierAtFinal:0,maxWeightBytes:0,cells:0,
  peakProductBytes:0,prefixDivisions:0,rebaseDivisions:0};}
function valuation(n,p,s){let r=0;while(n){n=Math.floor(n/p);s.smallDivisions++;r+=n}return r}
function choose(n,k,s){
 assert(Number.isInteger(n)&&Number.isInteger(k)&&0<=k&&k<=n&&n<=5778);
 k=Math.min(k,n-k);s.coefficientCalls++;let z=1n;
 if(!k)return z;
 for(const p of primes){
  if(p>n)break;
  const e=valuation(n,p,s)-valuation(k,p,s)-valuation(n-k,p,s);assert(e>=0);
  for(let i=0;i<e;i++){const q=BigInt(p);s.coefficientPairs+=bytes(z)*bytes(q);s.coefficientMultiplies++;z*=q;}
 }
 s.maxWeightBytes=Math.max(s.maxWeightBytes,bytes(z));return z;
}
function product(a,b,s){
 if(a===0n||b===0n)return 0n;if(a===1n)return b;if(b===1n)return a;
 s.wideMultiplies++;s.widePairs+=bytes(a)*bytes(b);const p=a*b;
 s.peakProductBytes=Math.max(s.peakProductBytes,bytes(p));return p;
}
function recordMemory(B,a,atBoundary,s){
 const raw=B.reduce((n,z)=>n+bytes(z),0);s.frontierPeak=Math.max(s.frontierPeak,raw);
 const alias=atBoundary&&a<B.length-1&&B[a]===B[a+1]?bytes(B[a]):0;
 s.aliasAdjustedFrontierPeak=Math.max(s.aliasAdjustedFrontierPeak,raw-alias);s.frontierAtFinal=raw;
}
function domain(S,L){assert(Number.isInteger(S)&&S>=0&&Array.isArray(L)&&L.length<=47&&S+sum(L)<=5778&&L.every(x=>Number.isInteger(x)&&x>=2&&x<=123));}
function seed(S,L){
 domain(S,L);const v=L.map(x=>x-1),y=[S];for(const x of v)y.push(y.at(-1)+x);
 const B=Array(L.length).fill(0n),s=fresh(),trace=crypto.createHash('sha256');let a=L.length-1;
 for(let d=L.length?y.at(-2):-1;d>=0;d--){
  while(a&&y[a-1]>=d)a--;const before=B.slice();
  for(let j=L.length-1;j>=a;j--){
   const x=y[j]-d,c=choose(x+v[j]-1,v[j]-1,s),right=j===L.length-1?1n:B[j+1],p=product(c,right,s);
   s.wideAdds++;s.wideAddBytes+=Math.max(bytes(B[j]),bytes(p));B[j]+=p;s.cells++;
   trace.update(JSON.stringify([d,j,bytes(c),bytes(right),bytes(B[j]),sha(B[j].toString(16))])+'\n');
  }
  // አስተመልስ ሕዋሳተ ዘአሐዱ diagonal፡ በኵሉ ምርመራ።
  for(let j=a;j<L.length;j++){
   const x=y[j]-d,c=choose(x+v[j]-1,v[j]-1,fresh()),right=j===L.length-1?1n:B[j+1];
   assert.equal(B[j]-c*right,before[j]);
  }
  recordMemory(B,a,y[a]===d,s);
 }
 return {B,v,y,N:B[0]??1n,stats:s,orderedTraceSHA256:trace.digest('hex')};
}
function exact(a,b,s){assert(a>=0n&&b>0n&&a%b===0n);s.prefixDivisions++;return a/b}
function unrank(L,rank,t){
 assert(rank>=1n&&rank<=t.N);const {v,y,N}=t,B=t.B.slice(),rem=L.map(()=>0),word=[],s=fresh();
 let u=0,d=0,P=1n;const originalRank=rank;
 function prior(j){const x=y[j]-d;assert(x>0);const c=choose(x+v[j]-1,v[j]-1,s),right=j===L.length-1?1n:B[j+1],p=product(c,right,s);assert(B[j]>=p);s.wideSubtracts++;s.wideSubtractBytes+=Math.max(bytes(B[j]),bytes(p));return B[j]-p;}
 while(word.length<sum(L)){
  const S=y[u]-d,F=S>0?(u===L.length?1n:prior(u)):0n,continuations=P*F;
  if(rank>continuations){
   assert(u<L.length);rank-=continuations;P*=choose(S+v[u]-1,v[u]-1,s);
   B[u]=0n;rem[u]=v[u];word.push(u++);
  }else{
   let mass=continuations,prefix=P,total=S,selected=-1;
   for(let j=u-1;j>=0;j--){
    const r=rem[j];if(!r)continue;
    const left=total===r?0n:exact(mass*BigInt(total-r),BigInt(total-1),s);
    const lp=total===r?0n:exact(prefix*BigInt(total-r),BigInt(total-1),s);
    if(rank>left){rank-=left;P=prefix-lp;selected=j;break}mass=left;prefix=lp;total-=r;
   }
   assert(selected>=0&&P>0n);rem[selected]--;word.push(selected);
   if(u<L.length){B[u]=F;for(let j=u+1;j<L.length;j++)B[j]=prior(j);}
   d++;
  }
  recordMemory(B,u,false,s);
 }
 assert.equal(u,L.length);assert.equal(rank,1n);assert.equal(P,1n);assert.equal(sum(rem),0);assert.equal(d,y.at(-1));
 return {rank:originalRank.toString(),word,wordSHA256:sha(Buffer.from(word)),stats:s,N:N.toString()};
}
function run(inputPath,outPath){
 const inputRaw=fs.readFileSync(inputPath),input=JSON.parse(inputRaw),raw=fs.readFileSync(path.join(__dirname,'sm83_v32_shared_prefix_qa.js'));
 assert.equal(input.schema,'sm83-v32-unscaled-input-v1');assert.equal(input.actual.length,6);
 assert.equal(crypto.createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),input.pinnedOracleBlob);
 const oracle=new Function(raw.toString()+'\nreturn optimizedSuite(true);')();
 const start=Date.now(),suites=[],counts={small:0,enumeratedWords:0,syntheticWords:0,actualWords:0,coefficientChecks:0};
 function deadline(){assert(Date.now()-start<240000,'E_WALL')}
 function ordinaryChoose(n,k){let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-i+1)/BigInt(i);return z;}
 for(let n=0;n<=80;n++)for(let k=0;k<=n;k++){assert.equal(choose(n,k,fresh()),ordinaryChoose(n,k));counts.coefficientChecks++;}
 function small(L){
  for(let S=0;S<=3;S++){deadline();const t=seed(S,L);assert.equal(t.N,oracle.suffix(S,L,0,{slots:0,ops:0}));counts.small++;}
  if(sum(L)<=9){const t=seed(0,L),words=oracle.oracle(L);assert.equal(t.N,BigInt(words.length));for(let i=0;i<words.length;i++){assert.deepEqual(unrank(L,BigInt(i+1),t).word,words[i]);counts.enumeratedWords++;}}
  if(L.length<3)for(let n=2;n<=4;n++)small([...L,n]);
 }
 small([]);
 let faces=0,nonunit=0;
 for(let v=1;v<=122;v++)for(let x=1;x+v<=5778;x++){
  // ሕብረተ ማዕዘን፡ (x+v-1)/x፤ unit እመ v=1 ባሕቲቱ።
  assert.equal(x+v-1===x,v===1);faces++;nonunit+=v!==1;
 }
 const cases=[{tag:'L282',S:0,L:Array(47).fill(6)},{tag:'S2000L5690',S:2000,L:Array(30).fill(123)},
  {tag:'L5778',S:0,L:[...Array(46).fill(123),120]},...input.actual.map(a=>({tag:'actual'+a.path,S:0,L:a.lengths,actual:a}))];
 for(const c of cases){
  deadline();const t=seed(c.S,c.L),expected=oracle.suffix(c.S,c.L,0,{slots:0,ops:0});assert.equal(t.N,expected);
  const r={tag:c.tag,S:c.S,lengths:c.L,Nbits:t.N.toString(2).length,countSHA256:sha(t.N.toString(16)),...t.stats,orderedTraceSHA256:t.orderedTraceSHA256,
   scratchLimit:98134,frontierOnlyFits:t.stats.aliasAdjustedFrontierPeak<=98134,
   schoolbook4TLower:t.stats.widePairs*4,budgetT:8426880000,words:[]};
  const jobs=c.actual?[{rank:BigInt(c.actual.rank),hash:c.actual.wordSHA256}]:c.S===0?
    [1n,(t.N+1n)/2n,t.N].map((rank,i)=>({rank,hash:input.synthetic.find(z=>z.total===sum(c.L)).wordSHA256[i]})):[];
  if(c.actual)assert.equal(t.N.toString(),c.actual.count);
  for(const j of jobs){deadline();const u=unrank(c.L,j.rank,t);assert.equal(u.wordSHA256,j.hash);const {word,N,...q}=u;r.words.push(q);if(c.actual)counts.actualWords++;else counts.syntheticWords++;}
  suites.push(r);console.log('UNSCALED_CASE=PASS '+JSON.stringify({tag:r.tag,Nbits:r.Nbits,frontier:r.frontierPeak,aliasFrontier:r.aliasAdjustedFrontierPeak,pairs:r.widePairs,words:r.words.length}));
 }
 const full=suites.find(x=>x.tag==='L5778');assert.equal(full.cells,131929);assert.equal(full.Nbits,31483);
 assert(full.aliasAdjustedFrontierPeak>98134);assert(full.schoolbook4TLower>8426880000);
 const report={schema:'sm83-v32-unscaled-frontier-v1',projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',result:'PASS',
  sourceSHA:process.env.GITHUB_SHA||require('node:child_process').execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),
  sourceSHA256:{'tests/sm83_v32_unscaled_frontier_qa.js':sha(fs.readFileSync(__filename)),
    'tests/sm83_v32_shared_prefix_qa.js':sha(raw),'tests/evidence/sm83_v32_unscaled_inputs_20261211.json':sha(inputRaw)},
  counts,scalarGauge:{faces,nonunit,unitIffV1:true,scope:'NONZERO_DIAGONAL_RESCALING_TO_UNIT_COEFFICIENTS_ONLY'},suites,
  coefficientGeneration:'PRIME_VALUATIONS_SMALL_INTEGER_DIVISION_WIDE_MULTIPLY_ONLY',
  prefixDivisionRetained:true,frontierDivisionUsed:false,rebaseDivisionUsed:false,
  targetNativeExecuted:false,fullStageAccepted:false,elapsedMS:Date.now()-start};
 fs.writeFileSync(outPath,JSON.stringify(report,null,2)+'\n');console.log('HOST_V32_UNSCALED_FRONTIER=PASS '+JSON.stringify(counts));
}
if(require.main===module)run(process.argv[2],process.argv[3]);
module.exports={seed,unrank,choose,fresh};
