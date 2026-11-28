// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host QA: closed two-label suffix and bounded-space ring selection.
// Neither routine is SM83 assembly or a complete V32 memory/CPU proof.
"use strict";
const assert=(v,m)=>{if(!v)throw Error(m)};
const M=(1n<<127n)-1n;
function choose(n,k,s){
 if(k<0||k>n)return 0n;
 k=Math.min(k,n-k);let x=1n;
 for(let i=1;i<=k;i++){x=x*BigInt(n-k+i)/BigInt(i);if(s)s.scalar++}
 return x;
}
// S anonymous already-started positions, a,b unstarted labels; lengths 1..123.
// Two-label count = C(S+a-1,a-1)*C(S+a+b-1,b-1)
// minus sum_j C(a+b-2,b-2-j)*C(a-1+j,j)*C(S+a,a+j).
// j <= min(b-2,S). Derivation: strict insertion-prefix at position k
// equals C(S+a-1,a-1)-C(S+a-k,a-1); sum against
// C(S+a+b-k-1,b-2). Expand second binomial by Vandermonde,
// use C(x,a-1)C(x-a+1,j)=C(a-1+j,j)C(x,a-1+j),
// and apply hockey-stick. Handle a=1 or b=1 explicitly.
// The j-term ratio is exact; no DP row, CRT, or full-width division.
function closed(S,L,s={scalar:0,wide:0,terms:0}){
 assert(Number.isInteger(S)&&S>=0&&L.length<=2&&L.every(r=>Number.isInteger(r)&&r>=1&&r<=123)&&S+L.reduce((a,b)=>a+b,0)<=5778,"domain");
 if(!L.length)return 1n;
 const [a,b]=L;
 if(a===1)return 1n;
 const base=choose(S+a-1,a-1,s);
 if(L.length===1||b===1)return base;
 let total=base*choose(S+a+b-1,b-1,s);s.wide++;
 let term=choose(a+b-2,b-2,s)*choose(S+a,a,s);s.wide++;
 const top=Math.min(b-2,S);
 for(let j=0;;j++){
  total-=term;s.terms++;
  if(j===top)break;
  const num=BigInt((b-2-j)*(a+j)*(S-j)),den=BigInt((a+j+1)*(a+j+1)*(j+1));
  const x=term*num;assert(x%den===0n,"term ratio");term=x/den;s.scalar++;
 }
 assert(total>0n,"positive");return total;
}
const mod=(x,m)=>((x%m)+m)%m;
const digit=(first,step,j,m)=>mod(first-1n+BigInt(step*j),m);
// Compute k via radix digit length of N-1, capacity residue via Horner.
// Reject iff complement D=M^k-1-W is less than capacity mod N.
// Compare radix digits LOW to HIGH: the most significant unequal digit wins.
// Destructively consume capacity residue, then reuse it for W mod N.
// R*N-sized storage is never needed: only N and one mutable residue,
// with one radix-digit growth allowance during modular multiplication.
function ring(n,first,step,m=M){
 assert(n>=1n&&m>=2n&&first>=1n&&first<=m&&[1,-1].includes(step),"ring domain");
 let r=n-1n,k=0;
 do{k++;r/=m}while(r);
 r=1n%n;
 for(let j=0;j<k;j++)r=r*m%n;
 let cmp=0;
 for(let j=0;j<k;j++){
  const d=m-1n-digit(first,step,j,m),q=r%m;r/=m;
  if(d!==q)cmp=d<q?-1:1;
 }
 assert(r===0n,"capacity residue consumed");
 if(cmp<0)return {rank:step===1?1n:n,digits:k,rejected:true};
 for(let j=k-1;j>=0;j--)r=(r*m+digit(first,step,j,m))%n;
 return {rank:r+1n,digits:k,rejected:false};
}
// Independent literal short/wide ring walk for small radices.
function brute(n,first,step,m){
 let k=1,cap=m;
 while(cap<n){cap*=m;k++}
 let w=0n,p=1n,d=first-1n;
 for(let j=0;j<k;j++){w+=p*d;p*=m;d=mod(d+BigInt(step),m)}
 let rejected=false;
 while(w>=cap/n*n){rejected=true;w=mod(w+BigInt(step),cap)}
 return {rank:w%n+1n,digits:k,rejected};
}
// Independently coded E..K arithmetic for actual inputs. Same normative
// recurrence, no fixture or Python oracle calls; factoradic unrank of order.
function flow(c,t){
 const save=x=>1n+mod(x-1n,M),sq=x=>x*x,B=BigInt;
 const sum=a=>a.reduce((s,x)=>s+x,0n);
 const day=x=>{let d=B(x+15055671);return d<0n?-2n*d:2n*d+1n};
 const A=day(c),T=day(t),w=[A,T,B(Math.abs(t-c)+1),A+T,B(t<c?1:t===c?2:3)];
 const stones=[null,[17n,29n,43n,71n,101n]],p=[3n,5n,7n,11n,13n];
 for(let i=2;i<=46;i++){let a=stones[i-1];stones.push(a.map((x,j)=>save(sq(x)+p[j]*a[(j+1)%5]+(j?a[(j+4)%5]:B(i)))))}
 function order(v){let k=Number((v-1n)%720n),a=[0,1,2,3,4,5],o=[];for(const f of [120,24,6,2,1,1]){o.push(a.splice(Math.floor(k/f),1)[0]);k%=f}return o}
 const drop=new Map;
 for(let k=1;k<=7;k++){let K=B(k),a=stones[k];let x=save(w[0]+(2n*K+1n)*w[1]+(3n*K+1n)*w[2]+(4n*K+2n)*w[3]+(4n*K+4n)*w[4]+sum(a));
  for(let j=0;j<7;j++)x=save(sq(x)+3n*x+a[j%5]+B(j+1));drop.set(1-k,x)}
 let q=[17,19,23,29,31,37].map((s,i)=>save(sq(w[0]+B(i+1)*w[1]+w[2]+w[3]+w[4]+B(s*s))+B(i+1)));
 let o;const primes=[3n,5n,7n,11n,13n,17n,19n,23n,29n,31n,37n,41n,43n,47n];
 for(let i=1;i<=46;i++){
  const a=stones[i],d1=drop.get(i-1),d3=drop.get(i-3),d7=drop.get(i-7);
  let x=save(sum(a.map((v,j)=>v*w[j]))+d1+3n*d3+5n*d7+B(i));
  for(let j=0;j<11;j++)x=save(sq(x)+primes[j]*x+primes[j+1]*d1+primes[j+2]*d3+primes[j+3]*d7+a[j%5]);
  drop.set(i,x);o=order(x);let out=Array(6);
  for(let j=0;j<6;j++){let id=o[j],prev=q[o[(j+5)%6]],next=q[o[(j+1)%6]],pour=j<3?save(sq(x)+a[j]*q[id]+B((2*(j+1)+1)*i)):0n;
   let u=q[id]+2n*prev+3n*next+pour+x+a[j%5];out[id]=save(sq(u)+5n*prev*next+B(i*(j+1)))}
  q=out;
 }
 const order46=o.slice();
 for(let r=1;r<=12;r++){let s=save(sum(q)+149n*B(r)),ord=order(s),out=Array(6);
  for(let j=0;j<6;j++){let id=ord[j],prev=q[ord[(j+5)%6]],next=q[ord[(j+1)%6]],u=q[id]+3n*prev+5n*next+s+B(r+(j+1)**2);out[id]=save(sq(u)+7n*prev*next)}q=out}
 const nxt=order46[(order46.indexOf(3)+1)%6],first=save(sq(q[3]+213n)+179n*q[nxt]+32n),dir=save(sq(first+226n)+193n*first+197n*q[5]);
 return {first,step:dir%2n?1:-1};
}
function suite(prior,actual){
 let checks=0,ringChecks=0,rejections=0;
 const compare=(S,L)=>{let a=closed(S,L),b=prior.suffix(S,L,0,{slots:0,ops:0});assert(a===b,"closed "+S+"/"+L);checks++};
 for(let S=0;S<=12;S++){compare(S,[]);for(let a=1;a<=12;a++){compare(S,[a]);for(let b=1;b<=12;b++)compare(S,[a,b])}}
 let seed=731;function next(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n}
 for(let j=0;j<180;j++){let a=1+next(123),b=1+next(123),S=next(5779-a-b);compare(S,[a,b])}
 const large=[];
 for(const [S,L] of [[5532,[123,123]],[5655,[123]],[5776,[1,1]],[0,[123,123]]]){
  let stats={scalar:0,wide:0,terms:0},old={slots:0,ops:0},t=Date.now(),a=closed(S,L,stats),ms=Date.now()-t,b=prior.suffix(S,L,0,old);
  assert(a===b,"large");checks++;large.push({S,L,bits:a.toString(2).length,stats,priorProducts:old.ops,ms});
 }
 for(let m=2n;m<=7n;m++)for(let first=1n;first<=m;first++)for(const step of [-1,1])for(let n=1n;n<=m*m*m;n++){
  const a=ring(n,first,step,m),b=brute(n,first,step,m);assert(a.rank===b.rank&&a.digits===b.digits&&a.rejected===b.rejected,"ring");ringChecks++;if(a.rejected)rejections++;
 }
 const rings=[];
 for(const v of actual){const f=flow(v.c,v.open+1),a=ring(BigInt(v.v32Count),f.first,f.step);assert(a.rank===BigInt(v.v32Rank)&&a.digits===v.digits,"actual ring "+v.c+"/"+v.open);rings.push({c:v.c,open:v.open,L:v.close-v.open,first:f.first.toString(),step:f.step,digits:a.digits,rejected:a.rejected,rankBits:a.rank.toString(2).length})}
 return {checks,ringChecks,rejections,large,rings};
}
if(typeof require!=="undefined"&&require.main===module){
 const fs=require("fs"),path=require("path");
 const prior=new Function(fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"),"utf8")+"\nreturn optimizedSuite(true);")();
 const raw=fs.readFileSync(0,"utf8").trim(),actual=raw?JSON.parse(raw):[];
 if(actual.length!==0&&actual.length!==6)throw Error("expected six actual structures");
 console.log("HOST_V32_CLOSED_RING="+JSON.stringify(suite(prior,actual)));
}
