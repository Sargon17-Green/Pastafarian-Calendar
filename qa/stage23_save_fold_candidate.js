// Stage23 QA-only native-program generator; never edit or load production bootstrap.
// node qa/stage23_save_fold_candidate.js /exact/path/bigint.false /exact/path/monster_bootstrap.false /new/output/dir
// Then run each manifest program with the pinned native interpreter under existing limits.
// No CI dispatch or Native PASS is claimed by generating these files.
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const M=(1n<<127n)-1n;
const digits=x=>{const a=[];do{a.push(Number(x%512n));x/=512n;}while(x);return a;};
const rec=x=>[x===0n?0:1,digits(x).length,...digits(x)];
const width=x=>digits(x).length;
const oracle=x=>x===0n?0n:1n+(x-1n)%M;
const hash=b=>crypto.createHash("sha256").update(b).digest("hex");
const blob=b=>crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex");
const candidate="{ QA only: op21, canonical nonnegative 1..32 limbs. Never load production bootstrap. }\nz;21=~[\"S23_FOLD_LAYOUT\"0 0/]?\n[\n k;\\z;2+z:b;a;!d;a;!e;a;!f;a;!i;a;!j;a;!l;a;!m;a;!n;a;!o;a;!p;a;!q;a;!r;a;!s;a;!t;a;!u;a;!v;a;!w;a;!x;a;!y;a;!z;22-k:\n k;1+g;!x:x;g;!y:\n y;g;!w:y;1+g;!n:\n n;1<n;32>|[\"S23_FOLD_WIDTH\"0 0/]?\n w;0<w;1>|[\"S23_FOLD_SIGN\"0 0/]?\n 0p:[n;p;>][y;2+p;+g;!f:f;0<f;511>|[\"S23_FOLD_DIGIT\"0 0/]?p;1+p:]#\n w;0=[n;1=f;0=&~[\"S23_FOLD_ZERO\"0 0/]?]?\n w;1=[f;0=[\"S23_FOLD_TOP\"0 0/]?]?\n 0v:\n [n;15>d:n;15=[y;16+g;!1>d:]?d;][\n  v;1+v:v;3>[\"S23_FOLD_ITER\"0 0/]?\n  15q:n;14-q;>[n;14-q:]?\n  z;s:0p:0e:\n  [q;p;>][\n   0f:0i:\n   p;14<[n;p;>[y;2+p;+g;!f:]?]?\n   p;14=[n;14>[y;16+g;!f:f;f;2/2*-f:]?]?\n   p;14+j:\n   n;j;>[y;2+j;+g;!i:i;2/i:]?\n   j;1+j:\n   n;j;>[y;2+j;+g;!l:l;l;2/2*-256*i;+i:]?\n   f;i;+e;+j:j;512/e:j;e;512*-a;!p;1+p:\n  ]#\n  e;a;!q;1+m:\n  1_d:[m;1>d;&][s;m;1-+g;!0=t:t;[m;1-m:]?t;~[0d:]?]#\n  z;r:1a;!m;a;!0p:[m;p;>][s;p;+g;!a;!p;1+p:]#\n  r;y:m;n:\n ]#\n { fresh even for zero and x<=M; never reuse a returned or input handle. }\n z;r:y;g;!a;!n;a;!0p:[n;p;>][y;2+p;+g;!a;!p;1+p:]#\n r;a;!k;2+g;!b:k;3+g;!d:k;4+g;!e:k;5+g;!f:k;6+g;!i:k;7+g;!j:k;8+g;!l:k;9+g;!m:k;10+g;!n:k;11+g;!o:k;12+g;!p:k;13+g;!q:k;14+g;!r:k;15+g;!s:k;16+g;!t:k;17+g;!u:k;18+g;!v:k;19+g;!w:k;20+g;!x:k;21+g;!y:k;g;!k:z;1-g;!\n]a;!\n";
// Every framed call adds 23 cells. Counts exclude caller's argument unless noted.
const add=(a,b)=>26+Math.max(width(a),width(b))+width(a+b);
const sub=(a,b)=>25+width(a)+width(a-b);
const half=a=>25+width(a)+width(a/2n);
function oldDivision(x){
 let count=48; // frame + two arg cells + op4
 if(x<M)return count+27+2;
 count+=54; // two op0 calls incl arguments
 let d=M,e=1n,q=0n,n=x;
 for(;;){count+=25;if(d>x)break;count+=2+add(d,d)+2+add(e,e);d*=2n;e*=2n;}
 count+=1+half(d)+1+half(e);d/=2n;e/=2n;
 while(e){count+=25;if(d<=n){count+=2+sub(n,d)+2+add(q,e);n-=d;q+=e;}
 count+=1+half(d)+1+half(e);d/=2n;e/=2n;}
 if(n!==x%M||q!==x/M)throw Error("division accounting");
 return count+2;
}
function foldPlan(x){
 let y=x,segments=[],folds=0;
 while(y>M){
  let q=Math.max(15,width(y)-14),next=(y&M)+(y>>127n);
  const scratch=digits(next);while(scratch.length<q+1)scratch.push(0);
  if(scratch.length!==q+1||++folds>3)throw Error("fold bound");
  segments.push(...scratch,...rec(next));y=next;
 }
 if(y!==oracle(x))throw Error("oracle");
 return {segments,result:rec(y),folds,cells:23+segments.length+rec(y).length};
}
const vars="bdefijlmnopqrstuvwxy".split(""); // frame slots 2..21
if(vars.length!==20)throw Error("frame registers");
const ascii=s=>Array.from(s,c=>c.charCodeAt(0)+",").join("");
const fail=tag=>ascii(tag)+"0 0/";
const finish=tag=>"§z;=~["+fail("S23_QA_PHYSICAL_DEPTH")+"]?\n[z;0>][%z;1-z:]#\n§0=~["+fail("S23_QA_NONEMPTY")+"]?\n"+ascii(tag+"\n")+"\n";
const literal=n=>n<0?String(-n)+"_":String(n);
function assertCell(address,value,tag){return address+"g;!"+literal(value)+"=~["+fail(tag)+"]?\n";}
function makePair(first,second){
 let code=candidate+"\n",heap=[],rows=[];
 const push=n=>{code+=literal(n)+"a;!\n";heap.push(n);};
 const checkPrefix=tag=>{for(let j=0;j<heap.length;j++)code+=assertCell(22+j,heap[j],tag+"_"+j);};
 for(const [index,value] of [first,second].entries()){
  const input=22+heap.length;for(const n of rec(value))push(n);
  push(234567+index); // independent prefix sentinel
  const arg=22+heap.length;push(input);
  const before=22+heap.length;
  const regs=vars.map((_,i)=>1000+100*index+i);
  for(let j=0;j<vars.length;j++)code+=regs[j]+vars[j]+":";
  code+="987654c:\n"+arg+" 21h;!!";
  // c is not framed: check it with result still above heap, then store handle.
  code+="c;987654=~["+fail("S23_FOLD_C")+"]?c:\n";
  code+="k;1_=~["+fail("S23_FOLD_K")+"]?\n";
  for(let j=0;j<vars.length;j++)code+=vars[j]+";"+regs[j]+"=~["+fail("S23_FOLD_REG_"+vars[j])+"]?\n";
  checkPrefix("S23_FOLD_PREFIX_"+index);
  const plan=foldPlan(value),resultHandle=before+22+plan.segments.length;
  code+="c;"+resultHandle+"=~["+fail("S23_FOLD_HANDLE")+"]?\n";
  code+="z;"+(before+plan.cells)+"=~["+fail("S23_FOLD_CELLS")+"]?\n";
  // The actual frame is [parent,arg,20 registers], then scratch/records, then fresh result and return cell.
  heap.push(-1,arg,...regs,...plan.segments,...plan.result,resultHandle);
  checkPrefix("S23_FOLD_AFTER_"+index);
  rows.push({input:value.toString(),expected:oracle(value).toString(),inputHandle:input,resultHandle,folds:plan.folds,newCells:plan.cells,oldCells:5723+oldDivision(value)});
 }
 code+=finish("S23_FOLD_PAIR_OK");
 return {code,rows,totalHeapCells:22+heap.length};
}
const max=(1n<<288n)-1n;
const pairs=[[0n,0n],[1n,1n],[M-1n,M],[M,M+1n],[2n*M,2n*M+1n],
 [M*M,M*M-1n],[1n<<126n,1n<<127n],[1n<<128n,(1n<<162n)-1n],
 [(1n<<287n),max],[max,max],[(1n<<160n)*M,(1n<<160n)*M-1n]];

function makeBaseline(pair,op){
 let code="",z=41,rows=[];
 const push=n=>{code+=literal(n)+"a;!\n";z++;};
 const check=(expr,value,tag)=>{code+=expr+literal(value)+"=~["+fail(tag)+"]?\n";};
 const checkRecord=(register,value,tag)=>{const a=rec(value);for(let i=0;i<a.length;i++)check(register+";"+i+"+g;!",a[i],tag+"_"+i);};
 for(const [index,x] of pair.entries()){
  const input=z;for(const n of rec(x))push(n);
  const divisor=z;for(const n of rec(M))push(n);
  const arg=z;push(input);if(op!==25)push(divisor);
  const delta=oldDivision(x)+(op===25?5723:op===16?49:0);
  code+=arg+" "+op+"h;!!b:\n";
  check("z;",z+delta,"S23_OLD_CELLS_"+op+"_"+index);
  if(op===15){
   code+="b;g;!d:b;1+g;!e:\n";
   checkRecord("d",x/M,"S23_OLD_QUOTIENT");
   checkRecord("e",x%M,"S23_OLD_REMAINDER");
  }else {
   // Preserve the independent zero oracle. The actual digits are emitted
   // before its assertion so the Native artifact can characterize a mismatch.
   if(op===25&&x===0n){
    code+=ascii("S23_OLD_ZERO_ACTUAL=")+"b;g;!.32,b;1+g;!.32,\n";
    code+='b;1+g;!e:e;1<e;32>|['+fail("S23_OLD_ZERO_DIAGNOSTIC_WIDTH")+']?0d:[e;d;>][b;2+d;+g;!.32,d;1+d:]#10,\n';
   }
   checkRecord("b",op===25?oracle(x):x%M,"S23_OLD_RESULT");
  }
  for(const [offset,n] of rec(x).entries())code+=assertCell(input+offset,n,"S23_OLD_INPUT");
  for(const [offset,n] of rec(M).entries())code+=assertCell(divisor+offset,n,"S23_OLD_DIVISOR");
  check("k;",-1,"S23_OLD_FRAME");z+=delta;
  rows.push({input:x.toString(),op,expectedCells:delta});
 }
 code+=finish("S23_OLD_COUNT_OK");return {code,rows,totalHeapCells:z};
}

function main(){
 const [input,bootstrapPath,out]=process.argv.slice(2);if(!input||!bootstrapPath||!out)throw Error("usage: bigint.false monster_bootstrap.false output-new-dir");
 const source=fs.readFileSync(input);if(blob(source)!=="1e8de1147ba46cd0eb75a47f24673bbd9783946f")throw Error("SOURCE_LOCK");
 const bootstrap=fs.readFileSync(bootstrapPath);if(blob(bootstrap)!=="f3e51dabc3c4afc95ad75ea79c572f5024f75a38")throw Error("BOOTSTRAP_LOCK");
 fs.mkdirSync(out,{recursive:false});
 let manifest=[];
 for(const [i,pair] of pairs.entries()){
  const p=makePair(...pair),name="pair_"+String(i).padStart(2,"0")+".false";
  const bytes=Buffer.concat([source,Buffer.from("\n"+p.code)]);
  fs.writeFileSync(path.join(out,name),bytes);
  manifest.push({file:name,sha256:hash(bytes),expectedStdout:"S23_FOLD_PAIR_OK\n",...{rows:p.rows,totalHeapCells:p.totalHeapCells}});
  for(const op of [15,16,25]){
   const q=makeBaseline(pair,op),oldName="old_"+op+"_"+String(i).padStart(2,"0")+".false";
   const oldBytes=Buffer.concat([source,Buffer.from("\n"),bootstrap,Buffer.from("\n"+q.code)]);
   fs.writeFileSync(path.join(out,oldName),oldBytes);
   manifest.push({file:oldName,sha256:hash(oldBytes),expectedStdout:op===25&&pair[0]===0n?"S23_OLD_ZERO_ACTUAL=0 1 0 \nS23_OLD_ZERO_ACTUAL=0 1 0 \nS23_OLD_COUNT_OK\n":"S23_OLD_COUNT_OK\n",rows:q.rows,totalHeapCells:q.totalHeapCells});
  }
 }
 fs.writeFileSync(path.join(out,"manifest.json"),JSON.stringify({sourceBlob:blob(source),bootstrapBlob:blob(bootstrap),runtimePin:"eb3135565a8670cced3f6bbca4dbf7b014c45634",scope:"QA only; Native not run",manifest},null,2)+"\n");
}
main();

// Width audit for op40, not an unrestricted public SAVE contract:
// input signed 64-bit; ordered day counts <2^65, inclusive distance <2^65,
// sum of counts <2^66. Use H=2^66 as strict common upper bound.
// op24: M^2 + 13M + M + 46 < 2^255.
// op29: initial < H + 4*32*H + 5M < 2^131; repeated < M^2+4M+7 <2^255.
// op31: initial product accumulation before each SAVE < M*H+M <2^194;
// predecessor sum before SAVE < 10M+46 <2^131;
// repeated < M^2+47M <2^255, remaining sites <49M <2^133.
// op37: < 9H+1378 <2^70.
// op38: A < 2M^2+600 <2^256; final <6M^2+8M+276 <2^257.
// op39: sum <6M+1788 <2^130; final <8M^2+9M+48 <2^258.
// Thus all integrated SAVE operands <=29 radix-512 limbs (<2^261).
// This bound uses op40's validated day domain and nonnegative internal values.
// Public op25 accepts wider and even negative allocated numbers in original code;
// do not replace it globally or silently narrow public op29/op31/op37 inputs.
// For 32 limbs: first fold <2^162, second <2^128, third <=M.
// Conservative candidate cumulative bound <=160 cells/call excluding caller arg;
// append-only physical peak is final z, no reclamation or aliasing.
// Old op25 cost 5723 + op15, op16 cost 49+op15 (nonnegative only).
// Old op15 exact recurrence above is static, pending independent Native count check.

// The independent QA subset interpreter observed a numeric assertion failure on old op25(0)
// after the exact allocation-count assertion. Source risk: g assumes no other temporary;
// the final zero/multiple predicate reads y while a prior boolean remains above heap.
// Keep the oracle zero; characterize actual old output with Native, do not fabricate RED.
