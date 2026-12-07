// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only two-diagonal inverse and moving-base cancellation experiment.
// No runtime change or full memory/cycle proof. Metrics exclude coefficient GCD,
// forward seed, ring, prefix, banks, caller, leases and scrub. operandBytes is
// sum of operand byte-width products for mul/div; not a clock estimate.
"use strict";
const crypto = require("node:crypto");
const PINNED_ORACLE_BLOB = "25ba632e849c71428dcb068b6176a0289bab2e7b";
const wordSha256 = word => crypto.createHash("sha256").update(Buffer.from(word)).digest("hex");
function pairedSuite(api){
 const sum=L=>L.reduce((a,b)=>a+b,0), abs=x=>x<0n?-x:x, bytes=x=>x===0n?0:Math.ceil(abs(x).toString(16).length/2);
 const gcd=(a,b)=>{a=abs(a);b=abs(b);while(b)[a,b]=[b,a%b];return a};
 const eq=(a,b)=>{if(a!==b)throw Error("exact mismatch")};
 const exact=(a,b)=>{if(b<=0n||a<0n||a%b!==0n)throw Error("nonintegral");return a/b};
 const rat=(n,d)=>{if(d<=0n)throw Error("denominator");const g=gcd(n,d);return [n/g,d/g]};
 const mul=(a,b)=>rat(a[0]*b[0],a[1]*b[1]);
 const add=(a,b)=>rat(a[0]*b[1]+b[0]*a[1],a[1]*b[1]);
 const weights=(x,v,S,last)=>last?[rat(S,x+v),[0n,1n]]:[rat(S,x),rat(-S*v,x*(x+v))];
 function walk(L,rank,table,pair){
  const {v,y,N}=table,m=L.length,B=table.B.slice(),rem=Array(m).fill(0),word=[];
  let u=0,d=0,P=1n,pending=false,live=B.reduce((a,b)=>a+bytes(b),0);
  const q={mul:0,div:0,add:0,operandBytes:0,scanBytes:0,maxCoeffBytes:0,maxDenBytes:0,frontierBytes:live,pairedCells:0,singleCells:0,fusedRebases:0};
  function product(a,b){if(b===1n)return a;if(b===0n||a===0n)return 0n;const z=a*b;q.mul++;q.operandBytes+=bytes(a)*bytes(b);q.scanBytes+=bytes(a)+bytes(b)+bytes(z);q.maxCoeffBytes=Math.max(q.maxCoeffBytes,bytes(b));return z}
  function divide(a,b){if(b===1n)return a;const z=exact(a,b);q.div++;q.operandBytes+=bytes(a)*bytes(b);q.scanBytes+=bytes(a)+bytes(b)+bytes(z);q.maxDenBytes=Math.max(q.maxDenBytes,bytes(b));return z}
  function plus(a,b){if(!a)return b;if(!b)return a;const z=a+b;q.add++;q.scanBytes+=bytes(a)+bytes(b)+bytes(z);return z}
  function ordinary(a,n,b){if(n===b)return a;const g=gcd(n,b);return divide(product(a,n/g),b/g)}
  function choose(n,k){k=Math.min(k,n-k);let z=1n;for(let i=1;i<=k;i++)z=exact(z*BigInt(n-k+i),BigInt(i));return z}
  function replace(j,z){live+=bytes(z)-bytes(B[j]);B[j]=z;q.frontierBytes=Math.max(q.frontierBytes,live)}
  function single(j,S,dd){const x=BigInt(y[j]-dd),s=BigInt(S),w=BigInt(v[j]);if(j===m-1)return ordinary(B[j],s,x+w);return ordinary(plus(B[j],-ordinary(B[j+1],w,x+w)),s,x)}
  // Compose inverse bidiagonal rows before touching wide operands. Rebase
  // divisor is included in the common denominator and cancelled by gcd.
  function linear(j,coeff,rebase=1n){let den=1n;for(const [,b] of coeff)den=den/gcd(den,b)*b;let c=coeff.map(([a,b])=>a*(den/b));den*=rebase;let g=den;for(const a of c)g=gcd(g,a);den/=g;c=c.map(a=>a/g);let z=0n;for(let i=0;i<c.length;i++){if(c[i]===0n)continue;z=plus(z,product(B[j+i],c[i]));}return divide(z,den)}
  function fused(j,S,dd,rebase=1n){const x=BigInt(y[j]-dd),s=BigInt(S),w=BigInt(v[j]),last=j===m-1;return linear(j,weights(x,w,s,last),rebase)}
  function double(j,S,dd){const x=BigInt(y[j]-dd),s=BigInt(S),w=BigInt(v[j]),last=j===m-1;const [a,b]=weights(x,w,s,last),[c,e]=weights(x-1n,w,s-1n,last);if(last)return linear(j,[mul(c,a)]);const [f,h]=weights(x+w,BigInt(v[j+1]),s,j+1===m-1);return linear(j,[mul(c,a),add(mul(c,b),mul(e,f)),mul(e,h)])}
  if(rank<1n||rank>N)throw Error("rank domain");
  while(word.length<sum(L)){
   const S=y[u]-d;let F=0n;if(S>0)F=u===m?1n:pending?double(u,S+1,d-1):single(u,S,d);
   const cont=P*F;
   if(rank>cont){if(u>=m)throw Error("start");rank-=cont;const factor=choose(S+v[u],v[u]);P*=exact(factor*BigInt(v[u]),BigInt(S+v[u]));replace(u,0n);
    for(let j=u+1;j<m;j++){if(pending){replace(j,fused(j,S+1,d-1,factor));q.fusedRebases++;}else if(factor!==1n)replace(j,divide(B[j],factor));}
    pending=false;rem[u]=v[u];word.push(u++);
   }else{
    let mass=cont,prefix=P,s=S,selected=-1;
    for(let j=u-1;j>=0;j--){const r=rem[j];if(!r)continue;const left=s===r?0n:exact(mass*BigInt(s-r),BigInt(s-1)),lp=s===r?0n:exact(prefix*BigInt(s-r),BigInt(s-1));if(rank>left){rank-=left;P=prefix-lp;selected=j;break}mass=left;prefix=lp;s-=r}
    if(selected<0||P<=0n)throw Error("selection");rem[selected]--;word.push(selected);
    if(u<m){if(pending){replace(u,F);for(let j=u+1;j<m;j++)replace(j,double(j,S+1,d-1));q.pairedCells+=m-u;pending=false;}
     else if(pair){pending=true;}else{replace(u,F);for(let j=u+1;j<m;j++)replace(j,single(j,S,d));q.singleCells+=m-u;}}
    d++;
   }
  }
  eq(u,m);eq(rank,1n);eq(P,1n);eq(sum(rem),0);eq(d,y[m]);eq(pending,false);return {word,q};
 }
 function compare(L,rank,t){const a=walk(L,rank,t,false),b=walk(L,rank,t,true);eq(a.word.join(),b.word.join());eq(a.word.join(),api.unrank(L,rank,t).word.join());return {single:a.q,pair:b.q,word:b.word,singleWord:a.word,pairWord:b.word}}
 return {walk,compare,eq};
}
function run(api,ref,actual){
 const p=pairedSuite(api);let cases=0,fused=0;
 function visit(L){const t=api.seed(0,L);p.eq(t.N,ref.suffix(0,L,0,{slots:0,ops:0}));for(const r of new Set([1n,(t.N+1n)/2n,t.N])){const x=p.compare(L,r,t);fused+=x.pair.fusedRebases;cases++}if(L.length<3)for(let n=2;n<=5;n++)visit([...L,n])}
 visit([]);
 if(fused===0)throw Error("moving base not exercised");
 const synthetic=[];for(const [S,L] of [[0,Array(47).fill(6)],[2000,Array(30).fill(123)],[0,[...Array(46).fill(123),120]]]){
 const t=api.seed(S,L);p.eq(t.N,ref.suffix(S,L,0,{slots:0,ops:0}));const row={S,total:S+L.reduce((a,b)=>a+b,0),Nbits:t.N.toString(2).length,seedState:t.stateBytes,seedRatios:t.ratios,words:[]};
 if(!S){for(const r of [1n,(t.N+1n)/2n,t.N]){const {word,...x}=p.compare(L,r,t);row.words.push(x)}}synthetic.push(row)}
 const paths=[];
 if(actual.length!==6)throw Error("expected six adaptive actual paths");
 for(let index=0;index<actual.length;index++){
  const row=actual[index],L=row.lengths;
  if(row.kind!=="actual"||row.path!==index+1)throw Error("actual path identity");
  if(!Array.isArray(row.word)||!Array.isArray(row.pinnedWord))throw Error("missing adaptive/pinned exact word");
  const t=api.seed(0,L);p.eq(t.N,BigInt(row.count));
  const {word,singleWord,pairWord,...metrics}=p.compare(L,BigInt(row.rank),t);
  p.eq(singleWord.join(),row.pinnedWord.join());
  p.eq(pairWord.join(),row.pinnedWord.join());
  p.eq(word.join(),row.pinnedWord.join());
  p.eq(row.word.join(),row.pinnedWord.join());
  p.eq(word.length,L.reduce((a,b)=>a+b,0));
  paths.push({path:row.path,length:word.length,seedState:t.stateBytes,seedRatios:t.ratios,...metrics,
    pinnedWordSha256:wordSha256(row.pinnedWord),pairedWordSha256:wordSha256(pairWord)});
 }
 return {cases,fused,synthetic,actual:paths,scope:"Host only; byte scans and width products cover inverse/probe/rebase operations, not seed, coefficient GCD, prefix/ring, caller, banks, lease, scrub or complete live memory."}
}
if(require.main===module){
 const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),vm=require("node:vm");
 const api=require("./sm83_v32_diagonal_qa.js");
 const raw=fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"));
 const blob=crypto.createHash("sha1").update("blob "+raw.length+"\0").update(raw).digest("hex");
 if(blob!==PINNED_ORACLE_BLOB)throw Error("oracle lock");
 const ref=vm.runInNewContext(raw.toString()+"\noptimizedSuite(true)");
 if(!process.argv[2])throw Error("missing adaptive actualPaths export");
 const data=JSON.parse(fs.readFileSync(process.argv[2],"utf8"));
 if(data.schema!=="sm83-v32-byte-bank-input-v1"||data.pinnedOracleBlob!==blob||data.actualPaths.length!==6)throw Error("actual input/provenance");
 const report=run(api,ref,data.actualPaths);
 console.log("HOST_V32_PAIRED_DIAGONAL=PASS "+JSON.stringify(report));
}
module.exports={pairedSuite,run};
