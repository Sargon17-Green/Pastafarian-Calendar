// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// መለወጫ integer Newton፤ ፍትነተ Host ባሕቲቱ።
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {choose,fresh}=require('./sm83_v32_unscaled_frontier_qa.js');
const root=path.resolve(__dirname,'..'),hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const abs=x=>x<0n?-x:x,bytes=x=>x===0n?0:Math.ceil(abs(x).toString(16).length/2),sum=a=>a.reduce((s,x)=>s+x,0);
const C=Array.from({length:9},(_,n)=>Array.from({length:n+1},(_,k)=>{let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-i+1)/BigInt(i);return z;}));
const configs=[2,4,8].flatMap(b=>[false,true].map(reverse=>({b,reverse,key:'B'+b+(reverse?'_REVERSE':'_FORWARD')})));
function encode(U,b,reverse){
 const out=[];for(let start=0;start<U.length;start+=b){const row=U.slice(start,start+b);if(reverse)row.reverse();
  while(row.length){out.push(row[0]);for(let k=0;k<row.length-1;k++)row[k]=row[k+1]-row[k];row.pop();}
 }return out;
}
function decode(V,b,reverse){
 const out=[];for(let start=0;start<V.length;start+=b){const z=V.slice(start,start+b),row=[];
  for(let t=0;t<z.length;t++)row.push(z.slice(0,t+1).reduce((a,v,k)=>a+C[t][k]*v,0n));
  if(reverse)row.reverse();out.push(...row);
 }return out;
}
class Blocks{
 constructor(m,b=2,reverse=true){
  this.m=m;this.b=b;this.reverse=reverse;this.V=Array(m).fill(0n);this.payload=0;this.context=[];this.caller=[];this.callerBytes=0;
  this.metadata=12*m+66;this.trace=crypto.createHash('sha256');
  this.s={readCalls:0,liftMultiplies:0,liftPairs:0,liftAdds:0,liftAddBytes:0,frontierMultiplies:0,frontierPairs:0,cellUpdates:0,
   statePeak:0,moduleLivePeak:0,withCallerLivePeak:0,coefficientPeak:0,traceEvents:0};
 }
 locate(j){const start=Math.floor(j/this.b)*this.b,n=Math.min(this.b,this.m-start);return {start,n,t:this.reverse?n-1-(j-start):j-start};}
 live(...scratch){const module=this.metadata+this.payload+sum([...this.context,...scratch].map(bytes));
  this.s.statePeak=Math.max(this.s.statePeak,this.payload);this.s.moduleLivePeak=Math.max(this.s.moduleLivePeak,module);
  this.s.withCallerLivePeak=Math.max(this.s.withCallerLivePeak,module+this.callerBytes+sum(this.caller.map(bytes)));
 }
 mul(a,b){if(abs(a)>1n&&abs(b)>1n){this.s.liftMultiplies++;this.s.liftPairs+=bytes(a)*bytes(b);}const p=a*b;this.live(a,b,p);return p;}
 add(a,b){const z=a+b;this.s.liftAdds++;this.s.liftAddBytes+=Math.max(bytes(a),bytes(b));this.live(a,b,z);return z;}
 get(j){assert(j>=0&&j<this.m);this.s.readCalls++;const {start,t}=this.locate(j);let value=0n;
  for(let k=0;k<=t;k++){const term=this.mul(C[t][k],this.V[start+k]);value=this.add(value,term);}return value;
 }
 peek(j){const {start,t}=this.locate(j);let value=0n;for(let k=0;k<=t;k++)value+=C[t][k]*this.V[start+k];return value;}
 change(j,delta){const {start,n,t}=this.locate(j);
  for(let k=t;k<n;k++){const term=this.mul((k-t)%2?-C[k][t]:C[k][t],delta),old=this.V[start+k],z=this.add(old,term);
   this.payload+=bytes(z)-bytes(old);this.V[start+k]=z;this.live(delta,term);
  }
 }
 coefficient(c){this.s.coefficientPeak=Math.max(this.s.coefficientPeak,bytes(c));this.context=[];this.live(c,c,5778n);}
 cell(j,c,right,sign,d){
  const delta=c*right;if(abs(c)>1n&&abs(right)>1n){this.s.frontierMultiplies++;this.s.frontierPairs+=bytes(c)*bytes(right);}
  this.context=[c,right,delta];this.live();this.change(j,BigInt(sign)*delta);this.s.cellUpdates++;
  this.trace.update(JSON.stringify([d,j,sign,bytes(c),bytes(right),bytes(delta),this.payload,this.s.moduleLivePeak])+'\n');this.s.traceEvents++;
  this.context=[];return delta;
 }
 finish(){return {...this.s,metadataBytes:this.metadata,orderedOperationTraceSHA256:this.trace.digest('hex')};}
}
function profile(U,profiles,d){
 for(const cfg of configs){const p=profiles[cfg.key],V=encode(U,cfg.b,cfg.reverse);assert.deepEqual(decode(V,cfg.b,cfg.reverse),U);
  const size=sum(V.map(bytes));p.payloadPeak=Math.max(p.payloadPeak,size);p.finalPayload=size;p.diagonals++;
  for(let start=0;start<U.length;start+=cfg.b){const a=U.slice(start,start+cfg.b),v=V.slice(start,start+cfg.b),n=a.length;
   const maxA=a.reduce((z,x)=>abs(x)>z?abs(x):z,0n),maxV=v.reduce((z,x)=>abs(x)>z?abs(x):z,0n);
   assert(maxV<=maxA*(1n<<BigInt(n-1)));p.maxGrowthBits=Math.max(p.maxGrowthBits,maxA&&maxV?Math.max(0,maxV.toString(2).length-maxA.toString(2).length):0);
  }
  p.trace.update(JSON.stringify([d,size,V.map(x=>hash(x.toString(16)))])+'\n');
 }
}
function seed(S,L){
 assert(Number.isInteger(S)&&S>=0&&L.length<=47&&S+sum(L)<=5778&&L.every(x=>Number.isInteger(x)&&x>=2&&x<=123));
 const v=L.map(x=>x-1),y=[S];for(const x of v)y.push(y.at(-1)+x);
 const U=Array(L.length).fill(0n),A=new Blocks(L.length),coeff=fresh();
 const profiles=Object.fromEntries(configs.map(c=>[c.key,{payloadPeak:0,finalPayload:0,diagonals:0,maxGrowthBits:0,trace:crypto.createHash('sha256')}]));
 let active=L.length-1;
 for(let d=L.length?y.at(-2):-1;d>=0;d--){
  while(active&&y[active-1]>=d)active--;
  for(let j=L.length-1;j>=active;j--){const x=y[j]-d,c=choose(x+v[j]-1,v[j]-1,coeff);A.coefficient(c);A.context=[c];
   const right=j===L.length-1?1n:A.get(j+1);assert.equal(right,j===L.length-1?1n:U[j+1]);
   A.cell(j,c,right,1,d);U[j]+=c*right;assert.equal(A.peek(j),U[j]);
  }
  assert.deepEqual(decode(A.V,2,true),U);profile(U,profiles,d);
 }
 const N=L.length?A.get(0):1n;
 for(const p of Object.values(profiles)){p.orderedStateTraceSHA256=p.trace.digest('hex');delete p.trace;}
 return {L,v,y,U,A,N,coeff,profiles};
}
function unrank(t,rank){
 const {L,v,y,N}=t;assert(rank>=1n&&rank<=N);const A=new Blocks(L.length);A.V=t.A.V.slice();A.payload=sum(A.V.map(bytes));
 const U=t.U.slice(),rem=L.map(()=>0),word=[],coeff=fresh();let u=0,d=0,P=1n;const original=rank;
 A.callerBytes=sum(L)+2*L.length;
 const caller=(...extra)=>{A.caller=[N,P,rank,...extra];A.live();};
 function prior(j,extra=[]){const x=y[j]-d;assert(x>0);const c=choose(x+v[j]-1,v[j]-1,coeff);caller(...extra);A.coefficient(c);A.context=[c];
  const right=j===L.length-1?1n:A.get(j+1),value=A.get(j)-c*right;assert.equal(value,U[j]-c*(j===L.length-1?1n:U[j+1]));assert(value>=0n);
  A.live(c,right,value);A.context=[];return {value,c,right};
 }
 function exact(a,b){assert(a>=0n&&b>0n&&a%b===0n);coeff.prefixDivisions++;caller(a,b);return a/b;}
 while(word.length<sum(L)){
  caller();const S=y[u]-d,F=S>0?(u===L.length?1n:prior(u).value):0n,continuations=P*F;caller(F,continuations);
  if(rank>continuations){
   assert(u<L.length);rank-=continuations;const c=choose(S+v[u]-1,v[u]-1,coeff);A.coefficient(c);caller(F,continuations,c);P*=c;
   const old=A.get(u);A.context=[old];A.change(u,-old);A.context=[];U[u]=0n;rem[u]=v[u];word.push(u++);
  }else{
   let mass=continuations,prefix=P,total=S,selected=-1;
   for(let j=u-1;j>=0;j--){const r=rem[j];if(!r)continue;
    const left=total===r?0n:exact(mass*BigInt(total-r),BigInt(total-1));
    const lp=total===r?0n:exact(prefix*BigInt(total-r),BigInt(total-1));caller(F,continuations,mass,prefix,left,lp);
    if(rank>left){rank-=left;P=prefix-lp;selected=j;break;}mass=left;prefix=lp;total-=r;
   }
   assert(selected>=0&&P>0n);rem[selected]--;word.push(selected);
   for(let j=u;j<L.length;j++){const z=prior(j,[F,continuations]);A.cell(j,z.c,z.right,-1,d);U[j]=z.value;assert.equal(A.peek(j),U[j]);}
   d++;
  }
  assert.deepEqual(decode(A.V,2,true),U);
 }
 assert.equal(u,L.length);assert.equal(rank,1n);assert.equal(P,1n);assert.equal(sum(rem),0);assert.equal(d,y.at(-1));
 return {rank:original.toString(),word,wordSHA256:hash(Buffer.from(word)),stats:A.finish(),prefixDivisions:coeff.prefixDivisions};
}
function run(inputPath,outPath){
 const started=Date.now(),deadline=()=>assert(Date.now()-started<480000,'E_WALL');
 const inputRaw=fs.readFileSync(inputPath),input=JSON.parse(inputRaw),raw=fs.readFileSync(path.join(__dirname,'sm83_v32_shared_prefix_qa.js'));
 assert.equal(input.schema,'sm83-v32-unscaled-input-v1');assert.equal(input.actual.length,6);
 assert.equal(crypto.createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),input.pinnedOracleBlob);
 const oracle=new Function(raw.toString()+'\nreturn optimizedSuite(true);')();
 const counts={basisVectors:0,signedLiftUpdates:0,smallCounts:0,enumeratedWords:0,actualWords:0,syntheticWords:0};
 for(let m=1;m<=8;m++)for(const cfg of configs){
  for(let j=0;j<m;j++){const U=Array(m).fill(0n);U[j]=1n;assert.deepEqual(decode(encode(U,cfg.b,cfg.reverse),cfg.b,cfg.reverse),U);counts.basisVectors++;}
  const U=Array.from({length:m},(_,j)=>BigInt(j%2?-257*(j+1):65536+j)),A=new Blocks(m,cfg.b,cfg.reverse);A.V=encode(U,cfg.b,cfg.reverse);A.payload=sum(A.V.map(bytes));
  for(let j=0;j<m;j++)for(const delta of [-65537n,-1n,0n,1n,65537n]){A.change(j,delta);U[j]+=delta;assert.deepEqual(decode(A.V,cfg.b,cfg.reverse),U);for(let k=0;k<m;k++)assert.equal(A.get(k),U[k]);counts.signedLiftUpdates++;}
 }
 function small(L){
  for(let S=0;S<=3;S++){deadline();const t=seed(S,L);assert.equal(t.N,oracle.suffix(S,L,0,{slots:0,ops:0}));counts.smallCounts++;}
  if(sum(L)<=9){const t=seed(0,L),words=oracle.oracle(L);assert.equal(t.N,BigInt(words.length));for(let i=0;i<words.length;i++){assert.deepEqual(unrank(t,BigInt(i+1)).word,words[i]);counts.enumeratedWords++;}}
  if(L.length<3)for(let n=2;n<=4;n++)small([...L,n]);
 }
 small([]);
 const previous=JSON.parse(fs.readFileSync(path.join(__dirname,'evidence/sm83_v32_unscaled_frontier_20261211.json')));
 const cases=[{tag:'L282',S:0,L:Array(47).fill(6)},{tag:'S2000L5690',S:2000,L:Array(30).fill(123)},
  {tag:'L5778',S:0,L:[...Array(46).fill(123),120]},...input.actual.map(a=>({tag:'actual'+a.path,S:0,L:a.lengths,actual:a}))];
 const suites=[];
 for(const c of cases){deadline();const t=seed(c.S,c.L),expected=oracle.suffix(c.S,c.L,0,{slots:0,ops:0});assert.equal(t.N,expected);
  const r={tag:c.tag,S:c.S,lengths:c.L,Nbits:t.N.toString(2).length,countSHA256:hash(t.N.toString(16)),profiles:t.profiles,
   directB2Reverse:t.A.finish(),coefficientGeneration:t.coeff,words:[]};
  const prior=previous.suites.find(x=>x.tag===c.tag);assert.equal(r.countSHA256,prior.countSHA256);assert.equal(r.directB2Reverse.frontierPairs,prior.widePairs);
  r.schoolbook4TLower=r.directB2Reverse.frontierPairs*4;r.scratchLimit=98134;r.budgetT=8426880000;
  const jobs=c.actual?[{rank:BigInt(c.actual.rank),hash:c.actual.wordSHA256}]:c.S===0?
   [1n,(t.N+1n)/2n,t.N].map((rank,i)=>({rank,hash:input.synthetic.find(z=>z.total===sum(c.L)).wordSHA256[i]})):[];
  if(c.actual)assert.equal(t.N.toString(),c.actual.count);
  for(const j of jobs){deadline();const q=unrank(t,j.rank);assert.equal(q.wordSHA256,j.hash);const {word,...w}=q;r.words.push(w);if(c.actual)counts.actualWords++;else counts.syntheticWords++;}
  suites.push(r);console.log('NEWTON_BLOCK_CASE=PASS '+JSON.stringify({tag:c.tag,profiles:Object.fromEntries(Object.entries(r.profiles).map(([k,v])=>[k,v.payloadPeak])),live:r.directB2Reverse.moduleLivePeak,pairs:r.directB2Reverse.frontierPairs,words:r.words.length}));
 }
 const sources=['tests/sm83_v32_newton_block_qa.js','tests/sm83_v32_unscaled_frontier_qa.js','tests/sm83_v32_shared_prefix_qa.js','tests/evidence/sm83_v32_unscaled_inputs_20261211.json','tests/evidence/sm83_v32_unscaled_frontier_20261211.json'];
 const report={schema:'sm83-v32-newton-block-v1',projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',result:'PASS',
  sourceSHA:process.env.GITHUB_SHA||require('node:child_process').execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),
  sourceSHA256:Object.fromEntries(sources.map(p=>[p,hash(fs.readFileSync(path.join(root,p)))])),
  candidate:'STATIC_CONTIGUOUS_NEWTON_BLOCKS_B2_B4_B8_BOTH_ORDERS',directSchedule:'B2_REVERSE_COPY_OUT_SIGN_MAGNITUDE',counts,suites,
  frontierDivisionUsed:false,rebaseDivisionUsed:false,prefixDivisionRetained:true,
  liveTraceScope:'FRONTIER_MODULE_WITH_ALL_SCHEDULE_SCRATCH_AND_DECLARED_METADATA;CALLER_TRACE_DIAGNOSTIC',
  targetNativeExecuted:false,fullStageAccepted:false,elapsedMS:Date.now()-started};
 fs.writeFileSync(outPath,JSON.stringify(report,null,2)+'\n');console.log('HOST_V32_NEWTON_BLOCK=PASS '+JSON.stringify(counts));
}
if(require.main===module)run(process.argv[2],process.argv[3]);
module.exports={encode,decode,Blocks,seed,unrank};
