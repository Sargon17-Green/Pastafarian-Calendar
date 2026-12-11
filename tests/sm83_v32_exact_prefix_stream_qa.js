"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const diag=require("./sm83_v32_diagonal_qa.js");
const pairOriginal=require("./sm83_v32_pair_diagonal_qa.js");
const multi=require("./sm83_v32_multi_modulus_qa.js");
const input=JSON.parse(fs.readFileSync(process.argv[2],"utf8"));
const bankText=fs.readFileSync(process.argv[3],"utf8");
assert.equal(input.schema,"sm83-v32-byte-bank-input-v1","የመግቢያ ቅርጽ");
const report=input.report;
assert.ok(report&&Array.isArray(report.actualPaths),"የሙሉ ሪፖርት");
const marker="HOST_V32_BYTE_BANK_INVOCATION=";
const bankLine=bankText.split(/\r?\n/).find(x=>x.includes(marker));
assert.ok(bankLine,"የbank ማስረጃ");
const bank=JSON.parse(bankLine.slice(bankLine.indexOf(marker)+marker.length));
const direct=new Function(fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"),"utf8")+"\nreturn optimizedSuite(true);")();

const bytes=x=>x===0n?0:Math.ceil(x.toString(2).length/8);
const gcd=(a,b)=>{while(b!==0n)[a,b]=[b,a%b];return a};
const mod=(a,m)=>((a%m)+m)%m;
const hashWord=w=>{let h=2166136261;for(const x of w)h=Math.imul(h^x,16777619)>>>0;return h.toString(16).padStart(8,"0")};

function makeStream(){
 let src=fs.readFileSync(path.join(__dirname,"sm83_v32_pair_diagonal_qa.js"),"utf8");
 const rep=(a,b,n)=>{assert.equal(src.split(a).length-1,1,"የለውጥ መለያ: "+n);src=src.replace(a,b)};
 rep("function sweep(S,L,bits){","function sweep(S,L,bits,initial=null,startD=null,precisionBits=64){","ርእሰ ተግባር");
 rep("K=BigInt(Math.max(0,bits-64))","K=BigInt(Math.max(0,bits-precisionBits))","የትክክለኛነት ስፋት");
 rep("B=Array(m).fill(0n);","B=initial?initial.slice():Array(m).fill(0n);","የቅድመ ሁኔታ");
 rep("for(let d=m?y[m-1]:-1;d>=0;d-=2){","for(let d=m?(startD===null?y[m-1]:startD):-1;d>=0;d-=2){","የመጀመሪያ ዲያጎናል");
 rep("let a=m-1,cells=0,read=0,write=0,metaR=0,metaW=0,odd=0,skipRead=0,skipWrite=0,checks=0,fallback1=0,fallback2=0,maxProduct=0n;","let a=m-1,cells=0,read=0,write=0,metaR=0,metaW=0,odd=0,skipRead=0,skipWrite=0,checks=0,fallback1=0,fallback2=0,maxProduct=0n,fallbackRead=0,fastCells=0,fallbackCells=0;","የfallback መቁጠሪያ");
 rep("const D=BigInt(p.D);let X=0n,lo=0n,hi=0n,R=0n;","const D=BigInt(p.D);let Xmod=0n,lo=0n,hi=0n,R=0n;","የሞዱሎ ድምር");
 rep("const z=inputs[i];X+=z*n;let l,h,r;","const z=inputs[i];Xmod=mod(Xmod+z*n,M);let l,h,r;","የሞዱሎ ስብስብ");
 rep("ok(lo<=X&&X<=hi&&R===X%D);","ok(lo<=hi&&R>=0n&&R<D,'የገደብ ማረጋገጫ');","የገደብ ማረጋገጫ");
 rep("if(lo/M!==hi/M){if(prior)fallback2++;else fallback1++}","const ambiguous=lo/M!==hi/M;let Q;if(ambiguous){if(prior)fallback2++;else fallback1++;fallbackCells++;let X=0n;for(const [i,n] of p.raw){X+=inputs[i]*n;fallbackRead+=bytes(inputs[i])+bytes(inputs[i]*n);}Q=X/M;ok(X%M===Xmod,'የfallback ቀሪ');}else{fastCells++;Q=lo/M;}","የfallback መንገድ");
 rep("const t=BigInt(t0)-((X/M+BigInt(t0))/D)*D;","const t=BigInt(t0)-((Q+BigInt(t0))/D)*D;","የተረጋገጠ ክፍል");
 rep("const num=X+t*M;ok(num>=0n&&num%D===0n);","const num=(Q+t)*M+Xmod;ok(num>=0n&&num%D===0n);","የተረጋገጠ ቁጥር");
 rep("return {q,lo:l,hi:h,X,t,D,raw:p.raw,inputs}","return {q,lo:l,hi:h,X:Xmod,t,D,raw:p.raw,inputs}","የቀድሞ ሁኔታ");
 rep("fallback1,fallback2,maxProduct:maxProduct.toString(),memory,idealT:","fallback1,fallback2,fallbackRead,fastCells,fallbackCells,maxProduct:maxProduct.toString(),memory,idealT:","የመጨረሻ መለኪያ");
 const fakeRequire=n=>n==="node:assert/strict"?assert:require(n);fakeRequire.main={};
 const loaded={exports:{}};
 return new Function("require","module",src+"\nreturn module.exports;")(fakeRequire,loaded);
}
function exactPrefix(S,L,d0){
 const m=L.length,v=L.map(x=>x-1),y=[S];for(const z of v)y.push(y[y.length-1]+z);
 assert.ok(d0>=0&&d0<=y[m-1],"የcheckpoint ድንበር");
 const B=Array(m).fill(0n);let a=m-1,cells=0,ratios=0,ratioBytes=0,addBytes=0,maxTemporaryBytes=0;
 function ratio(z,n,d){
  if(z===0n||n===0)return 0n;
  const numerator=z*BigInt(n),denominator=BigInt(d);
  assert.equal(numerator%denominator,0n,"ትክክለኛ ክፍፍል");
  const q=numerator/denominator;ratios++;
  ratioBytes+=bytes(z)+2*bytes(numerator)+bytes(q);
  maxTemporaryBytes=Math.max(maxTemporaryBytes,bytes(z)+bytes(numerator)+bytes(q));
  return q;
 }
 for(let d=y[m-1];d>=d0;d--){
  while(a&&y[a-1]>=d)a--;
  const b=y[a]-d||v[a];
  for(let j=m-1;j>=a;j--){
   const x=y[j]-d;let z;
   if(j===m-1)z=x===0?1n:ratio(B[j],x+v[j],b);
   else{const left=x===0?0n:ratio(B[j],x,b),right=ratio(B[j+1],v[j],x+v[j]);z=left+right;addBytes+=bytes(left)+bytes(right)+bytes(z)}
   B[j]=z;cells++;
  }
 }
 let common=0n;for(let j=a;j<m;j++)common=gcd(common,B[j]);
 return {B,active:m-a,cells,ratios,frontierBytes:B.slice(a).reduce((n,x)=>n+bytes(x),0),gcdBits:common===0n?0:common.toString(2).length,descriptorBytes:(m-a)*3,transferFloorT:4*(ratioBytes+addBytes),maxTemporaryBytes};
}
function inverseForAudit(a,m,stats){
 let r=m,s=mod(a,m),x=0n,y=1n;
 while(s!==0n){
  const q=r/s,rs=r-q*s,xs=x-q*y;
  stats.divSteps++;stats.divPairs+=bytes(r)*bytes(s);
  stats.mulPairs+=bytes(q)*bytes(s)+bytes(q)*bytes(y);
  stats.addBytes+=bytes(r)+bytes(q*s)+bytes(rs)+bytes(x)+bytes(q*y)+bytes(xs);
  stats.peakBytes=Math.max(stats.peakBytes,bytes(r)+bytes(s)+bytes(x)+bytes(y)+bytes(q)+bytes(q*s)+bytes(q*y)+bytes(rs)+bytes(xs));
  [r,s]=[s,rs];[x,y]=[y,xs];
 }
 assert.equal(r,1n,"የCRT ተቃራኒ ቁጥር");return mod(x,m);
}
function garnerAudit(rs,ms){
 const pre={divSteps:0,divPairs:0,mulPairs:0,addBytes:0,peakBytes:0},inverses=[];let P=1n;
 for(let i=0;i<ms.length;i++){inverses.push(inverseForAudit(P,ms[i],pre));P*=ms[i]}
 const rt={divPairs:0,mulPairs:0,addBytes:0,peakBytes:0},residueBytes=rs.reduce((n,x)=>n+bytes(x),0);
 let x=0n;P=1n;
 for(let i=0;i<rs.length;i++){
  const m=ms[i],diff=mod(rs[i]-x,m);if(x!==0n)rt.divPairs+=bytes(x)*bytes(m);
  const prod=diff*inverses[i];rt.mulPairs+=bytes(diff)*bytes(inverses[i]);
  const coeff=prod%m;rt.divPairs+=bytes(prod)*bytes(m);
  const term=P*coeff;rt.mulPairs+=bytes(P)*bytes(coeff);
  const nx=x+term,np=P*m;rt.mulPairs+=bytes(P)*bytes(m);
  rt.addBytes+=bytes(rs[i])+bytes(x)+bytes(diff)+bytes(x)+bytes(term)+bytes(nx)+bytes(P)+bytes(m)+bytes(np);
  rt.peakBytes=Math.max(rt.peakBytes,residueBytes+bytes(x)+bytes(P)+bytes(diff)+bytes(inverses[i])+bytes(prod)+bytes(coeff)+bytes(term)+bytes(nx)+bytes(np)+64);
  x=nx;P=np;
 }
 assert.equal(x,multi.crt(rs,ms),"Garner ከCRT ጋር");
 return {runtimeLowerBoundT:4*(rt.mulPairs+rt.divPairs+rt.addBytes),runtimeModelT:8*rt.mulPairs+12*rt.divPairs+8*rt.addBytes,peakBytes:rt.peakBytes,residueBytes,precompute:pre};
}
const stream=makeStream(),cap=report.sramPlan.maxUnrankScratchPayloadCapacity;
assert.equal(cap,98134,"የscratch አቅም");
assert.equal(bank.minScratchCapacityBytes,cap,"የbank እና adaptive አቅም");
function runHybrid(S,L,d0,setName){
 assert.ok(L.length<=47&&(S===0||L.length<=46)&&L.every(x=>x>=4&&x<=123)&&S+L.reduce((a,b)=>a+b,0)<=5778,"የወሰነ ግብዓት");
 const p=exactPrefix(S,L,d0),table=diag.seed(S,L),cert=multi.certify(multi.SETS[setName]),rs=[],rows=[];
 assert.ok(multi.MAX_WORDS_BOUND>table.N,"የተመጣጠነ ላይኛ ወሰን");
 assert.ok(cert.product>table.N,"የሞዱሎ ምርት");
 let saved=0,peak=0,modT=0;
 for(let i=0;i<cert.ms.length;i++){
  const bits=multi.SETS[setName][i],M=cert.ms[i],r=stream.sweep(S,L,bits,p.B.map(x=>x%M),d0-1,64);
  assert.equal(r.N,table.N%M,"የcheckpoint ቀሪ");
  assert.ok(r.checks>0,"የሁለት ደረጃ ፍተሻ");
  assert.equal(r.fallbackCells,0,"64-bit fallback");
  rs.push(r.N);
  const W=Math.ceil(bits/8),live=r.memory+saved+22+p.frontierBytes+p.descriptorBytes;
  peak=Math.max(peak,live);modT+=r.idealT;
  rows.push({bits,widthBytes:W,cells:r.cells,pairedStageChecks:r.checks,fastCells:r.fastCells,fallbackCells:r.fallbackCells,idealT:r.idealT,liveBytes:live});
  saved+=W;
 }
 assert.equal(multi.crt(rs,cert.ms),table.N,"የCRT ትክክለኛነት");
 const crt=garnerAudit(rs,cert.ms),modelT=p.transferFloorT+modT;
 const floorT=modelT+crt.runtimeLowerBoundT,modelPlus=modelT+crt.runtimeModelT;
 const peakWorkspace=Math.max(peak,crt.peakBytes);
 assert.ok(peak<=cap&&crt.peakBytes<=cap,"የscratch ጫፍ");
 return {S,L:L.reduce((a,b)=>a+b,0),setName,checkpointD:d0,Nbits:table.N.toString(2).length,productBits:cert.product.toString(2).length,unitChecks:cert.units,prefix:{active:p.active,cells:p.cells,ratios:p.ratios,frontierBytes:p.frontierBytes,gcdBits:p.gcdBits,descriptorBytes:p.descriptorBytes,transferFloorT:p.transferFloorT},rows,modularSuffixT:modT,modelT,crt:{runtimeLowerBoundT:crt.runtimeLowerBoundT,runtimeModelT:crt.runtimeModelT,peakBytes:crt.peakBytes,residueBytes:crt.residueBytes,precomputeDivSteps:crt.precompute.divSteps,precomputeDivPairs:crt.precompute.divPairs,precomputeMulPairs:crt.precompute.mulPairs},modelPlusCrtFloorT:floorT,modelPlusCrtModelT:modelPlus,peakDuringSweep:peak,peakWorkspaceBytes:peakWorkspace,savedResidueBytes:saved,headroomAfterCrtFloorT:8426880000-floorT};
}

const fullL=[...Array(46).fill(123),120],fullTable=diag.seed(0,fullL),fullN=fullTable.N;
const three=runHybrid(0,fullL,3300,"three"),four=runHybrid(0,fullL,2700,"four"),five=runHybrid(0,fullL,2700,"five"),fourTight=runHybrid(0,fullL,2900,"fourTight");
const baseline=pairOriginal.sweep(0,fullL,10771),fastFull=stream.sweep(0,fullL,10771,null,null,64);
assert.equal(fastFull.N,baseline.N,"64-bit ቀሪ");assert.equal(fastFull.cells,baseline.cells,"64-bit ሕዋስ");assert.equal(fastFull.idealT,baseline.idealT,"64-bit T");
const stress=stream.sweep(0,fullL,10771,null,null,8);
assert.ok(stress.fallbackCells>0,"fallback ግፊት");assert.equal(stress.N,fullN%((1n<<10771n)-1n),"fallback ቀሪ");assert.ok(stress.checks>0,"fallback ሁለተኛ ደረጃ");

const actualRows=[];
assert.equal(input.actualPaths.length,6,"ስድስቱ መንገዶች");
for(const item of input.actualPaths){
 const L=item.lengths,table=diag.seed(0,L),rank=BigInt(item.rank);
 assert.equal(table.N,BigInt(item.count),"እውነተኛ N");
 const u=diag.unrank(L,rank,table);
 assert.deepEqual(u.word,item.word,"unrank ቃል");assert.deepEqual(item.word,item.pinnedWord,"pinned ቃል");
 const ranked=direct.walk(L,0n,u.word);
 assert.equal(ranked.N,table.N,"ነጻ ቆጠራ");assert.equal(ranked.rank,rank,"ነጻ rank");
 assert.ok(report.actualPaths.some(x=>x.path===item.path),"የመንገድ ሪፖርት");
 actualRows.push({path:item.path,L:L.reduce((a,b)=>a+b,0),Nbits:table.N.toString(2).length,rankBits:rank.toString(2).length,wordLength:u.word.length,wordFNV32:hashWord(u.word),forwardCells:table.cells,forwardRatios:table.ratios,inverseUndoCells:u.undoCells,inverseProbes:u.probes,inverseRebases:u.rebases,inverseJoins:u.joins,independentRankAndWord:true});
}
const first=fullL.flatMap((n,j)=>Array(n).fill(j)),ids=fullL.map((_,i)=>i);
const last=[...ids,...ids.slice().reverse().flatMap(j=>Array(fullL[j]-2).fill(j)),...ids];
const middle=(fullN+1n)/2n,fullWords=[];
for(const [name,rank,expected] of [["rank1",1n,first],["middle",middle,null],["last",fullN,last]]){
 const u=diag.unrank(fullL,rank,fullTable),word=expected===null?direct.walk(fullL,rank).word:expected;
 assert.deepEqual(u.word,word,"5778 ቃል "+name);
 const ranked=direct.walk(fullL,0n,u.word);
 assert.equal(ranked.N,fullN,"5778 ቆጠራ "+name);assert.equal(ranked.rank,rank,"5778 rank "+name);
 fullWords.push({name,Nbits:fullN.toString(2).length,rankBits:rank.toString(2).length,wordLength:u.word.length,wordFNV32:hashWord(u.word),inverseUndoCells:u.undoCells,inverseProbes:u.probes,inverseRebases:u.rebases,inverseJoins:u.joins,independentRankAndWord:true});
}
const L2000=Array(30).fill(123),table2000=diag.seed(2000,L2000);
assert.equal(table2000.N,direct.suffix(2000,L2000,0,{slots:0,ops:0}),"S2000 ነጻ ቆጠራ");
const hybrid2000=runHybrid(2000,L2000,4000,"three");

const ringFloor=report.ringCycleModel.mandatoryOperationFloorT,ringDesign=report.ringCycleModel.designBudgetT;
const ringOutput=report.ringCycleModel.rankOutputAccessModel.perSymbolSwitchCycles+report.ringCycleModel.rankOutputAccessModel.chunkSwitchCycles;
const budget=8426880000,combined3=three.modelPlusCrtFloorT+ringFloor+ringOutput,combined4=four.modelPlusCrtFloorT+ringFloor+ringOutput,combined5=five.modelPlusCrtFloorT+ringFloor+ringOutput,combinedFourTight=fourTight.modelPlusCrtFloorT+ringFloor+ringOutput;
assert.ok(combined3>budget&&combined4>budget&&combined5>budget,"የቀደሙ ስብስቦች ከወሰን በላይ");
assert.ok(combinedFourTight<=budget,"የተመጣጠነ ወሰን በጀት ውስጥ");
assert.equal(bank.callerStateUnchanged,true,"caller ጥበቃ");
assert.equal(bank.reservedBanksUntouched,true,"የተያዙ ባንኮች");
assert.equal(bank.successOutputRetainedAndTailScrubbed,true,"የውጤት ጥበቃ");
assert.equal(bank.abortTemporaryLeasesScrubbed,true,"የlease ማጽዳት");
assert.equal(bank.nativeExecution,false,"Native ኣይደለም");
assert.equal(report.leaseRelease.ringOwnerReleased,true,"ring lease");
assert.equal(report.leaseRelease.unrankScratchOwnerReleased,true,"unrank scratch lease");
assert.equal(report.leaseRelease.outputOwnerRetained,true,"output owner");
assert.equal(bank.allocationFailureAtomic,true,"ፈተና ዘጉድለተ መጠን");
assert.equal(report.byteSuffixCycleModel.actualSm83Tcycles,"NOT_MEASURED_NO_V32_ASSEMBLY","SM83 T መለኪያ");
const peakScratch=Math.max(three.peakWorkspaceBytes,four.peakWorkspaceBytes,five.peakWorkspaceBytes,fourTight.peakWorkspaceBytes,hybrid2000.peakWorkspaceBytes,report.adaptiveTotals.byteSuffixPeakScratchBytes,bank.byteSuffixReplayPeakScratchBytes);
assert.ok(peakScratch<=cap,"ሙሉ scratch ጫፍ");

const result={
 schema:"sm83-v32-exact-prefix-stream-qa-v1",
 actualPaths:actualRows,
 full5778:{Nbits:fullN.toString(2).length,rows:fullWords},
 S2000L5690:{Nbits:table2000.N.toString(2).length,independentCountEqual:true,hybrid:hybrid2000},
 hybrid:{three,four,five,fourTight},
 fallbackStress:{precisionBits:8,fastCells:stress.fastCells,fallbackCells:stress.fallbackCells,fallback1:stress.fallback1,fallback2:stress.fallback2,fallbackReadBytes:stress.fallbackRead,pairedStageChecks:stress.checks,exactResidue:true},
 sram:{capacityBytes:cap,peakScratchBytes:peakScratch,headroomBytes:cap-peakScratch,countPeakThreeBytes:three.peakDuringSweep,countPeakFourBytes:four.peakDuringSweep,countPeakFiveBytes:five.peakDuringSweep,countPeakFourTightBytes:fourTight.peakDuringSweep,crtPeakThreeBytes:three.crt.peakBytes,crtPeakFourBytes:four.crt.peakBytes,crtPeakFiveBytes:five.crt.peakBytes,crtPeakFourTightBytes:fourTight.crt.peakBytes,adaptivePeakBytes:report.adaptiveTotals.byteSuffixPeakScratchBytes,bankPeakBytes:bank.byteSuffixReplayPeakScratchBytes,ringRankBytes:bank.maxRankBytes,outputBytes:bank.maxOutputBytes,stackMeasured:false},
 callerAndBanks:{callerStateUnchanged:bank.callerStateUnchanged,reservedBanksUntouched:bank.reservedBanksUntouched,successOutputRetainedAndTailScrubbed:bank.successOutputRetainedAndTailScrubbed,abortTemporaryLeasesScrubbed:bank.abortTemporaryLeasesScrubbed,totalBankSwitches:bank.totalBankSwitches,byteSuffixReplayFourTProxy:bank.byteSuffixReplayFourTProxy,byteSuffixReplayScrubBytes:bank.byteSuffixReplayScrubBytes,adaptiveSixPathAllocationZeroBytes:report.adaptiveTotals.byteFrameAllocationZeroBytes,adaptiveSixPathReleaseZeroBytes:report.adaptiveTotals.byteFrameReleaseZeroBytes,adaptiveSixPathOutputTailScrubBytes:report.adaptiveTotals.byteFrameOutputTailScrubBytes,adaptiveSixPathFourTProxy:report.adaptiveTotals.byteSuffixFourTProxy,adaptiveSixPathScrubBytes:report.adaptiveTotals.byteSuffixScrubBytes,leases:report.leaseRelease},
 T:{budgetT:budget,threeCountPlusCrtFloorT:three.modelPlusCrtFloorT,fourCountPlusCrtFloorT:four.modelPlusCrtFloorT,fiveCountPlusCrtFloorT:five.modelPlusCrtFloorT,fourTightCountPlusCrtFloorT:fourTight.modelPlusCrtFloorT,ringMandatoryFloorT:ringFloor,ringDesignBudgetT:ringDesign,ringOutputAccessT:ringOutput,combinedThreeFloorT:combined3,combinedFourFloorT:combined4,combinedFiveFloorT:combined5,combinedFourTightFloorT:combinedFourTight,threeOverBudgetT:combined3-budget,fourOverBudgetT:combined4-budget,fiveOverBudgetT:combined5-budget,fourTightHeadroomT:budget-combinedFourTight,fourTightWithinFloorBudget:combinedFourTight<=budget,fiveWithinFloorBudget:combined5<=budget,fourCountPlusCrtModelT:four.modelPlusCrtModelT,fourTightCountPlusCrtModelT:fourTight.modelPlusCrtModelT,certifiedCountBoundBits:multi.MAX_WORDS_BOUND.toString(2).length,actualSm83TcyclesMeasured:false,fullBudgetAccepted:false},
 gcd:{threeCheckpointBits:three.prefix.gcdBits,fourCheckpointBits:four.prefix.gcdBits,fiveCheckpointBits:five.prefix.gcdBits,fourTightCheckpointBits:fourTight.prefix.gcdBits,twoModulusReductionAvailable:false},
 stage1Status:"OPEN",
 nativeV32Executed:false
};
console.log("HOST_V32_EXACT_PREFIX_STREAM=PASS "+JSON.stringify(result));
