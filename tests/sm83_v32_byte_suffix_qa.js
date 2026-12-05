// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only byte suffix model, no Native execution.
"use strict";
function suite(bankSource,directSource) {
 const ok=(x,m)=>{if(!x)throw Error(m)};
 const equal=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
 const api=new Function(bankSource.slice(0,bankSource.indexOf("const inputPath = process.argv[2];")).replace(/^const (fs|path) = require.*;\n/gm,"")+"\nreturn {Pool,createArena,karatsubaProduct,addShiftedSlot};")();
 const direct=new Function(directSource+"\nreturn optimizedSuite(true);")();
 function count(S,L,external=null){
  const m=L.length,r=L.slice().reverse(),T=[0];for(const x of r)T.push(T[T.length-1]+x);
  ok(m>=0&&m<=4&&S>=0&&Number.isInteger(S)&&L.every(x=>Number.isInteger(x)&&x>=1&&x<=123)&&S+T[m]<=5778,"domain");
  const p=external?external.pool:new api.Pool();
  const rankLength=external?external.rankLength:4028,outputLength=external?external.outputLength:4334,before=p.switches;
  let ownerBefore=null,rankBefore=null,outputBefore=null,reservedBefore=null,callerBefore=null;
  if(external){
   ok(p.owner[3]===43&&p.owner[4]===44&&p.owner.slice(5).every(x=>x===45),"external owner layout");
   ownerBefore=p.owner.slice();rankBefore=p.mem[3].slice(rankLength,2*rankLength);outputBefore=p.mem[4].slice(0,outputLength);
   reservedBefore=p.mem.slice(0,3).map(b=>b.slice());callerBefore=external.callerState?Uint8Array.from(external.callerState):null;
  }else ok(p.alloc(41,1)===0&&p.alloc(42,1)===0&&p.alloc(43,11)===0,"alloc");
  const raw=api.createArena(p,rankLength,outputLength),io={readBytes:0,writeBytes:0};
  // Reserve 512 bytes in the ring-owner scratch prefix for a persistent
  // four-label seed. The caller rank starts at rankLength and is never aliased.
  // Upper bound: 3376 bits (422 bytes) for S+sum(L)<=5778 and each L[i]<=123.
  const CACHE_BYTES=512,cacheEnabled=Boolean(external&&external.seedCache);
  const A=cacheEnabled?{
   get(i){io.readBytes++;return raw.get(i+CACHE_BYTES)},
   set(i,v){io.writeBytes++;return raw.set(i+CACHE_BYTES,v)},
   slot(n){ok(raw.used()+n<=raw.capacity-CACHE_BYTES,"seed cache reserve");return raw.slot(n)},
   capacity:raw.capacity-CACHE_BYTES,used:raw.used,crossings:raw.crossings,peakUsed:raw.peakUsed,mark:raw.mark,rewind:raw.rewind
  }:{get(i){io.readBytes++;return raw.get(i)},set(i,v){io.writeBytes++;return raw.set(i,v)},slot:raw.slot,capacity:raw.capacity,used:raw.used,crossings:raw.crossings,peakUsed:raw.peakUsed,mark:raw.mark,rewind:raw.rewind};
  const cacheSlot=cacheEnabled?{address:-CACHE_BYTES,length:CACHE_BYTES,n:external.seedCache.n||0}:null;
  const cacheEligible=cacheEnabled&&L.length===4&&L.every(x=>x>1);
  let seedCacheHit=false,seedCacheUpdated=false;
  const W=Math.ceil((4*(S+T[m])+32)/8),s={mulBytes:0,divBytes:0,addBytes:0,carrySteps:0,basePairs:0,addSubBytes:0,nodes:0,maxDepth:0,oneSkips:0};
  const slot=()=>({...A.slot(W),n:0}),get=(a,i)=>i<a.n?A.get(a.address+i):0;
  const put=(a,i,v)=>{ok(i<a.length,"overflow");A.set(a.address+i,v)};
  const trim=a=>{while(a.n&&get(a,a.n-1)===0)a.n--};
  function add(a,b){let c=0,n=Math.max(a.n,b.n);for(let i=0;i<n;i++){let v=get(a,i)+get(b,i)+c;put(a,i,v&255);c=v>>>8;s.addBytes++;if(c)s.carrySteps++}a.n=n;if(c){put(a,n,c);a.n++}}
  function mulSmall(a,k){ok(Number.isInteger(k)&&k>=0&&k<=5778,"mulSmall");if(!k){a.n=0;return}let c=0;for(let i=0;i<a.n;i++){let v=get(a,i)*k+c;put(a,i,v&255);c=Math.floor(v/256);s.mulBytes++;if(c)s.carrySteps++}while(c){put(a,a.n++,c&255);c=Math.floor(c/256);s.carrySteps++}}
  function divSmall(a,k){ok(Number.isInteger(k)&&k>0&&k<=5778,"divSmall");let rem=0;for(let i=a.n-1;i>=0;i--){let v=rem*256+get(a,i);put(a,i,Math.floor(v/k));rem=v%k;s.divBytes++}ok(rem===0,"nonexact division");trim(a)}
  function ratio(a,n,d){if(!a.n||!n){a.n=0;return}if(n!==d){mulSmall(a,n);divSmall(a,d)}}
  if(cacheEnabled){
   const c=external.seedCache;
   if(!cacheEligible)c.valid=false;
   else if(c.valid&&Array.isArray(c.L)&&c.L.length===4&&c.L.every((x,i)=>x===L[i])){
    if(c.S===S){cacheSlot.n=c.n;seedCacheHit=true}
    else if(c.S===S+1){
     cacheSlot.n=c.n;
     ratio(cacheSlot,c.S,c.S+T[m]-2);
     c.S=S;c.n=cacheSlot.n;seedCacheHit=true;seedCacheUpdated=true;
    }else c.valid=false;
   }else c.valid=false;
  }
  function choose(a,n,k){a.n=0;if(k<0||k>n)return;a.n=1;put(a,0,1);k=Math.min(k,n-k);for(let i=1;i<=k;i++)ratio(a,n-k+i,i)}
  const isOne=a=>a.n===1&&get(a,0)===1;
  function multiply(a,b){
   if(!a.n||!b.n){a.n=0;return}
   if(isOne(b)){s.oneSkips++;return}
   if(isOne(a)){const n=b.n;for(let i=0;i<n;i++)put(a,i,get(b,i));a.n=n;s.oneSkips++;return}
   const mark=A.mark(),n=a.n+b.n,prod=A.slot(n+1);
   for(let i=0;i<prod.length;i++)A.set(prod.address+i,0);
   for(let i=0;i<a.n;i+=97)for(let j=0;j<b.n;j+=97){
    const sub=A.mark(),x=A.slot(97),y=A.slot(97),z=A.slot(194),nx=Math.min(97,a.n-i),ny=Math.min(97,b.n-j);
    for(let k=0;k<97;k++){A.set(x.address+k,k<nx?get(a,i+k):0);A.set(y.address+k,k<ny?get(b,j+k):0)}
    api.karatsubaProduct(A,x,y,z,s,8,0);
    for(let k=nx+ny;k<194;k++)ok(A.get(z.address+k)===0,"padding");
    api.addShiftedSlot(A,prod,z,i+j,nx+ny,s);A.rewind(sub)
   }
   ok(n<=a.length&&A.get(prod.address+n)===0,"product capacity");
   for(let i=0;i<n;i++)put(a,i,A.get(prod.address+i));a.n=n;trim(a);A.rewind(mark)
  }
  // A singleton forces all previous occurrences before it and all later
  // first occurrences after it. Split into independent non-singleton blocks.
  const out=slot();choose(out,0,0);
  function segment(S,L){
   const m=L.length;if(!m)return;
   const r=L.slice().reverse(),T=[0];for(const x of r)T.push(T[T.length-1]+x);
   const mark=A.mark(),part=slot();
   if(m===1)choose(part,S+L[0]-1,L[0]-1);
   else {
     const B=Array.from({length:m},slot),tmp=slot();
     if(cacheEligible&&m===4&&seedCacheHit){
      ok(cacheSlot.n<=B[1].length,"cached seed width");
      for(let i=0;i<cacheSlot.n;i++)put(B[1],i,get(cacheSlot,i));
      B[1].n=cacheSlot.n;
     }else{
      choose(B[1],S+T[m]-2,T[m]-2);
      for(let i=2;i<=m;i++){choose(tmp,T[i]-3,r[i-1]-2);multiply(B[1],tmp)}
      if(cacheEligible&&m===4){
       ok(B[1].n<=CACHE_BYTES,"seed cache width");
       cacheSlot.n=B[1].n;
       for(let i=0;i<B[1].n;i++)put(cacheSlot,i,get(B[1],i));
       external.seedCache.valid=true;external.seedCache.S=S;
       external.seedCache.L=L.slice();external.seedCache.n=B[1].n;
      }
     }
     for(let k=2;k<=T[m-1]+1;k++){
      add(part,B[m-1]);if(k===T[m-1]+1)break;
      for(let j=m-1;j>=1;j--){
       if(j>1)add(B[j],B[j-1]);
       for(let i=j+1;i<=m&&B[j].n;i++){
        if(k>=T[i-1]+1){B[j].n=0;break}
        ratio(B[j],T[i-1]+1-k,T[i]-1-k)
       }
       if(B[j].n)ratio(B[j],T[m]-k,S+T[m]-k)
      }
     }
   
   }
   multiply(out,part);A.rewind(mark);
  }
  let start=0,prior=S;
  for(let i=0;i<=L.length;i++)if(i===L.length||L[i]===1){
   segment(prior,L.slice(start,i));start=i+1;prior=0;
  }
  let answer=0n;for(let i=out.n-1;i>=0;i--)answer=answer*256n+BigInt(get(out,i));
  const peak=A.peakUsed(),used=A.used(),crossings=A.crossings(),mathReadBytes=io.readBytes,mathWriteBytes=io.writeBytes;
  for(let i=0;i<used;i++)A.set(i,0);
  const scrubWrites=io.writeBytes-mathWriteBytes;
  for(let i=0;i<used;i++)ok(A.get(i)===0,"scratch scrub");
  if(external){
   ok(p.owner.every((x,i)=>x===ownerBefore[i]),"external owner map changed");
   ok(equal(p.mem[3].slice(rankLength,2*rankLength),rankBefore),"external rank/caller frame changed");
   ok(equal(p.mem[4].slice(0,outputLength),outputBefore),"external output changed");
   ok(p.mem.slice(0,3).every((b,i)=>equal(b,reservedBefore[i])),"external reserved bank changed");
   if(callerBefore)ok(equal(external.callerState,callerBefore),"external caller state changed");
  }else{
   ok(p.release(43)===0&&p.release(42)===0&&p.release(41)===0,"release");
   ok(p.mem.slice(3).every(b=>b.every(x=>x===0))&&p.owner.slice(3).every(x=>x===0),"scrub");
  }
  const switches=p.switches-before;
  const floor=4*(s.mulBytes+s.divBytes+s.addBytes+s.basePairs+s.addSubBytes+s.carrySteps+switches);
  const cacheLen=cacheEligible&&external.seedCache.valid?external.seedCache.n:0;
  return {answer,s,peak,peakLiveBytes:peak+cacheLen,used,crossings,switches,
   readBytes:io.readBytes,writeBytes:io.writeBytes,scrubBytes:used,scrubWrites,floor,
   scratchCapacity:A.capacity,fullScratchCapacity:raw.capacity,
   seedCacheEligible:cacheEligible,seedCacheHit,seedCacheUpdated,
   seedCacheBytes:cacheLen,seedCacheReservedBytes:cacheEnabled?CACHE_BYTES:0}
 }
 // Independent forward insertion oracle; binomial coefficients update by their own ratio.
 function oracle(S,L){let row=null,total=1n;for(const r of L){if(r===1){S++;row=Array(S+1).fill(0n);row[S]=total;continue}let next=Array(S+r+1).fill(0n),pref=row?0n:total,w=1n;for(let i=1;i<=r-2;i++)w=w*BigInt(S+i)/BigInt(i);total=0n;for(let k=1;k<=S+1;k++){if(row)pref+=row[k-1]||0n;next[k]=pref*w;total+=next[k];if(k<=S)w=w*BigInt(S+1-k)/BigInt(S+r-1-k)}row=next;S+=r}return total}
 const totals={cases:0,mulBytes:0,divBytes:0,addBytes:0,carrySteps:0,basePairs:0,addSubBytes:0,nodes:0,oneSkips:0,readBytes:0,writeBytes:0,scrubBytes:0,scrubWrites:0,switches:0,peak:0,maxFloor:0},profiles=[];
 function test(S,L,large=false){const q=count(S,L),a=oracle(S,L),b=direct.suffix(S,L,0,{slots:0,ops:0});ok(q.answer===a&&a===b,"differential "+S+"/"+L);totals.cases++;for(const k of ["mulBytes","divBytes","addBytes","carrySteps","basePairs","addSubBytes","nodes","oneSkips"])totals[k]+=q.s[k];totals.readBytes+=q.readBytes;totals.writeBytes+=q.writeBytes;totals.scrubBytes+=q.scrubBytes;totals.scrubWrites+=q.scrubWrites;totals.switches+=q.switches;totals.peak=Math.max(totals.peak,q.peak);totals.maxFloor=Math.max(totals.maxFloor,q.floor);if(large)profiles.push({S,L,bits:a.toString(2).length,...q.s,readBytes:q.readBytes,writeBytes:q.writeBytes,scrubBytes:q.scrubBytes,scrubWrites:q.scrubWrites,used:q.used,peak:q.peak,switches:q.switches,floor:q.floor})}
 for(let S=0;S<=3;S++)for(let m=0;m<=4;m++)for(let i=0;i<3**m;i++)test(S,Array.from({length:m},(_,j)=>1+Math.floor(i/3**j)%3));
 for(const [S,L] of [[0,[123,123,123]],[5409,[123,123,123]],[5286,[123,123,123,123]],[3877,[98,122,105]],[0,[123,123,123,123]],[5410,[123,1,123,121]],[5531,[1,123,1,122]],[5532,[123,123]]])test(S,L,true);
 ok(totals.oneSkips>0,"multiply-by-one identity path was not exercised");
 function seedCacheProfileRun(useCache){
  const pool=new api.Pool();
  ok(pool.alloc(41,1)===0&&pool.alloc(42,1)===0&&pool.alloc(43,11)===0,"seed-cache test leases");
  const rankLength=4028,outputLength=4334;
  const rankBytes=Uint8Array.from({length:rankLength},(_,i)=>(i*29+7)&255);
  const outputBytes=Uint8Array.from({length:outputLength},(_,i)=>(i*13+0x5B)&255);
  pool.mem[3].set(rankBytes,rankLength);pool.mem[4].set(outputBytes,0);
  const callerState=Uint8Array.from([0x13,0x37,0x5A,0xC3,0xE1,0x08,0x91]);
  const external={pool,rankLength,outputLength,callerState};
  if(useCache)external.seedCache={valid:false};
  const L=[123,123,123,123],S0=5286,metrics={calls:0,cacheEligibleCalls:0,cacheHits:0,cacheUpdates:0,basePairs:0,mulBytes:0,divBytes:0,addBytes:0,addSubBytes:0,carrySteps:0,nodes:0,readBytes:0,writeBytes:0,scrubBytes:0,scrubWrites:0,bankSwitches:0,fourTProxy:0,peakLiveBytes:0,seedCacheBytes:0,seedCacheReservedBytes:0};
  for(let i=0;i<20;i++){
   const S=S0-i,q=count(S,L,external),expected=oracle(S,L),independent=direct.suffix(S,L,0,{slots:0,ops:0});
   ok(q.answer===expected&&expected===independent,"seed-cache independent differential "+S);
   ok(q.seedCacheEligible===useCache,"seed-cache eligibility mismatch");
   if(useCache){ok(q.seedCacheHit===(i>0)&&q.seedCacheUpdated===(i>0),"seed-cache transition mismatch "+i);}
   else ok(!q.seedCacheHit&&!q.seedCacheUpdated,"uncached baseline unexpectedly hit cache");
   metrics.calls++;metrics.cacheEligibleCalls+=q.seedCacheEligible?1:0;metrics.cacheHits+=q.seedCacheHit?1:0;metrics.cacheUpdates+=q.seedCacheUpdated?1:0;
   for(const k of ["basePairs","mulBytes","divBytes","addBytes","addSubBytes","carrySteps","nodes","readBytes","writeBytes","scrubBytes","scrubWrites"])metrics[k]+=q.s[k]||q[k]||0;
   metrics.bankSwitches+=q.switches;metrics.fourTProxy+=q.floor;metrics.peakLiveBytes=Math.max(metrics.peakLiveBytes,q.peakLiveBytes);
   metrics.seedCacheBytes=Math.max(metrics.seedCacheBytes,q.seedCacheBytes||0);metrics.seedCacheReservedBytes=Math.max(metrics.seedCacheReservedBytes,q.seedCacheReservedBytes||0);
   ok(q.peakLiveBytes<=q.fullScratchCapacity,"seed-cache peak exceeds full arena");
  }
  ok(equal(pool.mem[3].slice(rankLength,2*rankLength),rankBytes),"seed-cache rank preservation");
  ok(equal(pool.mem[4].slice(0,outputLength),outputBytes),"seed-cache output preservation");
  ok(pool.release(41)===0&&pool.release(43)===0,"seed-cache ring/scratch release");
  ok(pool.mem[3].every(x=>x===0)&&pool.mem.slice(5).every(x=>x.every(v=>v===0)),"seed-cache ring/scratch scrub");
  ok(equal(pool.mem[4].slice(0,outputLength),outputBytes),"seed-cache output owner retained");
  if(useCache)ok(!external.seedCache.valid||metrics.cacheHits===19,"seed-cache metadata");
  ok(pool.release(42)===0,"seed-cache output release");
  return metrics;
 }
 const seedCacheBaseline=seedCacheProfileRun(false),seedCacheCached=seedCacheProfileRun(true);
 const seedCacheBasePairReduction=1-seedCacheCached.basePairs/seedCacheBaseline.basePairs;
 const seedCacheFourTReduction=1-seedCacheCached.fourTProxy/seedCacheBaseline.fourTProxy;
 ok(seedCacheCached.cacheEligibleCalls===20&&seedCacheCached.cacheHits===19&&seedCacheCached.cacheUpdates===19,"seed-cache 20-state reuse gate");
 ok(seedCacheCached.seedCacheBytes<=512&&seedCacheCached.seedCacheReservedBytes===512,"seed-cache bounded storage gate");
 ok(seedCacheBasePairReduction>0.90&&seedCacheFourTReduction>0.08,"seed-cache improvement gate");
 const seedCacheProfile={baseline:seedCacheBaseline,cached:seedCacheCached,basePairReduction:seedCacheBasePairReduction,fourTReduction:seedCacheFourTReduction,oracleCases:20,independentOracle:true,nativeExecution:false};
 return {totals,profiles,seedCacheProfile,nativeExecution:false,scope:"0–4 labels including singleton barriers; byte reads/writes and scratch scrub measured; 4T proxy includes modeled carry steps and bank switches; not timing"};
}
if(typeof require!=="undefined"&&require.main===module){const fs=require('fs'),path=require('path'),read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');console.log('HOST_V32_BYTE_SUFFIX='+JSON.stringify(suite(read('sm83_v32_byte_bank_invocation_qa.js'),read('sm83_v32_shared_prefix_qa.js'))));}
