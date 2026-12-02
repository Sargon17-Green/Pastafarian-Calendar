// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only byte suffix model, no Native execution.
"use strict";
function suite(bankSource,directSource) {
 const ok=(x,m)=>{if(!x)throw Error(m)};
 const api=new Function(bankSource.slice(0,bankSource.indexOf("const inputPath = process.argv[2];")).replace(/^const (fs|path) = require.*;\n/gm,"")+"\nreturn {Pool,createArena,karatsubaProduct,addShiftedSlot};")();
 const direct=new Function(directSource+"\nreturn optimizedSuite(true);")();
 function count(S,L){
  const m=L.length,r=L.slice().reverse(),T=[0];for(const x of r)T.push(T[T.length-1]+x);
  ok(m>=0&&m<=4&&S>=0&&Number.isInteger(S)&&L.every(x=>Number.isInteger(x)&&x>=1&&x<=123)&&S+T[m]<=5778,"domain");
  const p=new api.Pool();ok(p.alloc(41,1)===0&&p.alloc(42,1)===0&&p.alloc(43,11)===0,"alloc");
  const A=api.createArena(p,4028,4334),before=p.switches,W=Math.ceil((4*(S+T[m])+32)/8),s={mulBytes:0,divBytes:0,addBytes:0,carrySteps:0,basePairs:0,addSubBytes:0,nodes:0,maxDepth:0};
  const slot=()=>({...A.slot(W),n:0}),get=(a,i)=>i<a.n?A.get(a.address+i):0;
  const put=(a,i,v)=>{ok(i<a.length,"overflow");A.set(a.address+i,v)};
  const trim=a=>{while(a.n&&get(a,a.n-1)===0)a.n--};
  function add(a,b){let c=0,n=Math.max(a.n,b.n);for(let i=0;i<n;i++){let v=get(a,i)+get(b,i)+c;put(a,i,v&255);c=v>>>8;s.addBytes++;if(c)s.carrySteps++}a.n=n;if(c){put(a,n,c);a.n++}}
  function mulSmall(a,k){ok(Number.isInteger(k)&&k>=0&&k<=5778,"mulSmall");if(!k){a.n=0;return}let c=0;for(let i=0;i<a.n;i++){let v=get(a,i)*k+c;put(a,i,v&255);c=Math.floor(v/256);s.mulBytes++;if(c)s.carrySteps++}while(c){put(a,a.n++,c&255);c=Math.floor(c/256);s.carrySteps++}}
  function divSmall(a,k){ok(Number.isInteger(k)&&k>0&&k<=5778,"divSmall");let rem=0;for(let i=a.n-1;i>=0;i--){let v=rem*256+get(a,i);put(a,i,Math.floor(v/k));rem=v%k;s.divBytes++}ok(rem===0,"nonexact division");trim(a)}
  function ratio(a,n,d){if(!a.n||!n){a.n=0;return}if(n!==d){mulSmall(a,n);divSmall(a,d)}}
  function choose(a,n,k){a.n=0;if(k<0||k>n)return;a.n=1;put(a,0,1);k=Math.min(k,n-k);for(let i=1;i<=k;i++)ratio(a,n-k+i,i)}
  function multiply(a,b){
   if(!a.n||!b.n){a.n=0;return}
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
     choose(B[1],S+T[m]-2,T[m]-2);
     for(let i=2;i<=m;i++){choose(tmp,T[i]-3,r[i-1]-2);multiply(B[1],tmp)}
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
  const peak=A.peakUsed(),switches=p.switches-before;
  ok(p.release(43)===0&&p.release(42)===0&&p.release(41)===0,"release");
  ok(p.mem.slice(3).every(b=>b.every(x=>x===0))&&p.owner.slice(3).every(x=>x===0),"scrub");
  const floor=4*(s.mulBytes+s.divBytes+s.addBytes+s.basePairs+s.addSubBytes+switches);
  return {answer,s,peak,switches,floor}
 }
 // Independent forward insertion oracle; binomial coefficients update by their own ratio.
 function oracle(S,L){let row=null,total=1n;for(const r of L){if(r===1){S++;row=Array(S+1).fill(0n);row[S]=total;continue}let next=Array(S+r+1).fill(0n),pref=row?0n:total,w=1n;for(let i=1;i<=r-2;i++)w=w*BigInt(S+i)/BigInt(i);total=0n;for(let k=1;k<=S+1;k++){if(row)pref+=row[k-1]||0n;next[k]=pref*w;total+=next[k];if(k<=S)w=w*BigInt(S+1-k)/BigInt(S+r-1-k)}row=next;S+=r}return total}
 const totals={cases:0,mulBytes:0,divBytes:0,addBytes:0,carrySteps:0,basePairs:0,addSubBytes:0,nodes:0,switches:0,peak:0,maxFloor:0},profiles=[];
 function test(S,L,large=false){const q=count(S,L),a=oracle(S,L),b=direct.suffix(S,L,0,{slots:0,ops:0});ok(q.answer===a&&a===b,"differential "+S+"/"+L);totals.cases++;for(const k of ["mulBytes","divBytes","addBytes","carrySteps","basePairs","addSubBytes","nodes"])totals[k]+=q.s[k];totals.switches+=q.switches;totals.peak=Math.max(totals.peak,q.peak);totals.maxFloor=Math.max(totals.maxFloor,q.floor);if(large)profiles.push({S,L,bits:a.toString(2).length,...q.s,peak:q.peak,switches:q.switches,floor:q.floor})}
 for(let S=0;S<=3;S++)for(let m=0;m<=4;m++)for(let i=0;i<3**m;i++)test(S,Array.from({length:m},(_,j)=>1+Math.floor(i/3**j)%3));
 for(const [S,L] of [[0,[123,123,123]],[5409,[123,123,123]],[5286,[123,123,123,123]],[3877,[98,122,105]],[0,[123,123,123,123]],[5410,[123,1,123,121]],[5531,[1,123,1,122]],[5532,[123,123]]])test(S,L,true);
 return {totals,profiles,nativeExecution:false,scope:"0–4 labels including singleton barriers; count only; 4T per modeled operation is a proxy, not timing"};
}
if(typeof require!=="undefined"&&require.main===module){const fs=require('fs'),path=require('path'),read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');console.log('HOST_V32_BYTE_SUFFIX='+JSON.stringify(suite(read('sm83_v32_byte_bank_invocation_qa.js'),read('sm83_v32_shared_prefix_qa.js'))));}
