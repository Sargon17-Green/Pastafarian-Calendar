'use strict';
// Independent section V: count ordered endpoint words by insertion, not by
// enumerating the candidate's states. All ranks are zero based.
// For active months with positive remaining counts r_i and prefix sums s_i,
// P = product C(s_i-1,r_i-1) counts words with ordered last occurrences.
// Inserting an unopened month of length r>=2 into a fixed active word:
// k old letters follow its first occurrence; its last is after all k.
// Choose C(k+r-2,r-2) placements for the interior letters. Later unopened
// months can be inserted only after this first occurrence. Hence
// W_j(n)=sum_{k=0}^n C(k+r-2,r-2) W_{j+1}(k+r-1), W_m(n)=1.
// For r=1 all active letters must precede it: W_j(n)=W_{j+1}(0).
// A prefix block has P*W_j(n) completions. Removing an active letter
// changes P by exact ratios of the binomial factors. No V source is used.
function makeWeave(lens){
 const m=lens.length,L=lens.reduce((a,b)=>a+b,0),W=Array(m+1);W[m]=Array(L+1).fill(1n);
 if(!m||lens.some(x=>!Number.isSafeInteger(x)||x<1))throw Error('length');
 let prefix=L;
 for(let j=m-1;j>=0;j--){
  const r=lens[j];prefix-=r;const row=[];let sum=0n,b=1n;
  for(let n=0;n<=prefix;n++){
   if(r===1){row.push(W[j+1][0]);continue;}
   sum+=b*W[j+1][n+r-1];row.push(sum);b=b*BigInt(n+r-1)/BigInt(n+1);
  }
  W[j]=row;
 }
 function choose(n,k){let b=1n;k=Math.min(k,n-k);for(let i=1;i<=k;i++)b=b*BigInt(n-k+i)/BigInt(i);return b;}
 function unrank(rank,stop=L){
  if(rank<0n||rank>=W[0][0]||!Number.isInteger(stop)||stop<0||stop>L)throw Error('rank/stop');
  let j=0,n=0,P=1n;const rem=lens.map(()=>0),out=[];
  for(let t=0;t<stop;t++){
   let found=false,s=0;const sums=rem.map(r=>s+=r);let num=1n,den=1n;const nextP=[];
   for(let i=j-1;i>=0;i--){
    const r=rem[i],si=sums[i];if(!r)continue;
    if(r>1||si===1){
     const a=si===1?1n:BigInt(r-1),b=si===1?1n:BigInt(si-1);
     const q=P*num*a,div=den*b;if(q%div)throw Error('fraction');nextP[i]=q/div;
    }
    if(si>1){num*=BigInt(si-r);den*=BigInt(si-1);}
   }
   for(let i=0;i<=j&&i<m;i++){
    let p,nn,jj=j;
    if(i===j){
     const r=lens[j];if(r===1&&n!==0)continue;
     p=P*(r===1?1n:choose(n+r-2,r-2));nn=n+r-1;jj=j+1;
    }else{if(nextP[i]===undefined)continue;p=nextP[i];nn=n-1;}
    const block=p*W[jj][nn];if(rank>=block){rank-=block;continue;}
    out.push(i+1);if(i===j){rem[i]=lens[i]-1;j++;}else rem[i]--;
    P=p;n=nn;found=true;break;
   }
   if(!found)throw Error('unrank');
  }
  if(stop===L&&(rank!==0n||n!==0||j!==m))throw Error('terminal');
  return out;
 }
 return {count:W[0][0],unrank};
}
// Exhaustively enumerate via complete words; filter by first/last endpoint
// order, independently of the insertion recurrence or prefix-block logic.
function brute(lens){
 const a=[],r=lens.slice(),out=[];
 function f(){
  if(r.every(x=>x===0)){
   for(let i=1;i<lens.length;i++)
    if(a.indexOf(i)>=a.indexOf(i+1)||a.lastIndexOf(i)>=a.lastIndexOf(i+1))return;
   out.push(a.slice());return;
  }
  for(let i=0;i<r.length;i++){if(!r[i])continue;r[i]--;a.push(i+1);f();a.pop();r[i]++;}
 }
 f();return out;
}
function verifySmall(){
 let cases=0,ranks=0;
 function test(l){
  const b=brute(l),w=makeWeave(l);
  if(w.count!==BigInt(b.length))throw Error('count '+l);
  for(let i=0;i<b.length;i++){if(String(b[i])!==String(w.unrank(BigInt(i))))throw Error('rank '+l+' '+i);ranks++;}
  cases++;
 }
 function rec(l,m){if(!m){test(l);return;}for(let x=1;x<=3;x++)rec([...l,x],m-1);}
 for(let m=1;m<=4;m++)rec([],m);
 console.log('POST55_WEAVE_SMALL_PASS CASES='+cases+' RANKS='+ranks);
}
function dateIndices(sauce,partialDate,selection,c,t){
 const r=partialDate(sauce,c,t),w=makeWeave(r.monthLengths);
 const p=sauce(BigInt(c),BigInt(r.open)+1n);
 const rank=selection(p,4,32,w.count)-1n;
 const word=w.unrank(rank,r.dayInYear),j=word[word.length-1];
 return [r.year,r.cutletIndex,r.dayInCutlet,r.monthIndices[j-1],word.filter(x=>x===j).length];
}
const vectors=[
 [-15055671,-15055671,5000,10,503,20,56],
 [-15055671,-15055672,5000,10,502,32,21],
 [-15055671,-15055670,5000,14,1,29,38],
 [-15055671,-15056171,5000,10,3,1,29],
 [-15055671,-15055171,5000,14,500,18,76],
 [-15055671,-15061671,4999,5,158,43,3],
 [-15055671,-15049671,5001,12,95,5,81],
 [-15056905,-15056448,5000,9,167,10,65],
 [-15054437,-15053449,5000,14,10,1,45],
 [-15058171,-15053171,5002,5,288,29,13]
];
function verifyDates(sauce,partialDate,selection){
 for(const [c,t,y,k,d,m,md] of vectors){
  const got=dateIndices(sauce,partialDate,selection,c,t),want=[String(y),k,d,m,md];
  if(JSON.stringify(got)!==JSON.stringify(want))throw Error('AC.1 mismatch '+JSON.stringify({c,t,got,want}));
  console.log(JSON.stringify({c,t,got}));
 }
 console.log('POST55_DATE_ORACLE_PASS AC1=10/10 FIELDS=50/50');
}
module.exports={makeWeave,dateIndices,verifySmall,verifyDates};
if(require.main===module){
 const {sauce}=require('./phase_oracle.js'),{partialDate,selection}=require('./partial_date_oracle.js');
 verifySmall();verifyDates(sauce,partialDate,selection);
}
