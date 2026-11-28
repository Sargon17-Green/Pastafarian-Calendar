'use strict';
// Post55 independent numeric-index oracle, sections L-U, W and partial X.
// V (month weave) is deliberately NOT implemented. No complete expected dates.
const F=-15055671n,M=(1n<<127n)-1n;
const mod=(x,n)=>((x%n)+n)%n,save=x=>1n+mod(x-1n,M);
function selection(phase,b,z,N){
  if(N<1n)throw Error('empty choice');
  const q=phase.bowls,o=phase.order46,i=o.indexOf(b),next=o[(i+1)%6];
  z=BigInt(z);
  const a=save((q[b-1]+z+181n)**2n+179n*q[next-1]+z);
  const d=save((a+z+194n)**2n+193n*a+197n*q[5]);
  const s=d%2n===1n?1n:-1n;
  let w=a,space=M;
  if(N>M){
    w=1n;space=1n;
    for(let j=0n;space<N;j++){
      w+=mod(a-1n+s*j,M)*space;space*=M;
    }
  }
  const limit=space/N*N;
  if(w>limit)w=s===1n?1n:limit;
  return 1n+mod(w-1n,N);
}
function falling(n,k){let r=1n;for(let i=0;i<k;i++)r*=BigInt(n-i);return r;}
function permutations(n,k,rank){
  const pool=Array.from({length:n},(_,i)=>i+1),result=[];
  for(let i=0;i<k;i++){
    const block=falling(n-i-1,k-i-1),j=Number(rank/block);
    if(j>=pool.length)throw Error('permutation rank overflow');
    result.push(pool.splice(j,1)[0]);rank%=block;
  }
  return result;
}
function lengths(total,k,lo,hi,rankFn){
  const dp=[Array(total+1).fill(0n)];dp[0][0]=1n;
  for(let i=1;i<=k;i++){
    const row=Array(total+1).fill(0n);let window=0n;
    for(let s=0;s<=total;s++){
      if(s>=lo)window+=dp[i-1][s-lo];
      if(s>hi)window-=dp[i-1][s-hi-1];
      row[s]=window;
    }
    dp.push(row);
  }
  let rank=rankFn(dp[k][total]),rest=total;const out=[];
  for(let i=k;i>0;i--){
    let found=false;
    for(let x=lo;x<=Math.min(hi,rest);x++){
      const block=dp[i-1][rest-x];
      if(rank<block){out.push(x);rest-=x;found=true;break;}
      rank-=block;
    }
    if(!found)throw Error('length unrank overflow');
  }
  return out;
}
function cutletComposition(total,k,mandatory,rankFn){
  const memo=new Map();
  function count(pos,left,seen){
    if(left===0)return pos===total&&seen?1n:0n;
    if(total-pos<left)return 0n;
    const key=pos+','+left+','+seen;
    if(memo.has(key))return memo.get(key);
    let r=0n;
    for(let x=1;x<=total-pos-left+1;x++){
      const next=pos+x;if(!seen&&next>mandatory)break;
      r+=count(next,left-1,seen||next===mandatory);
    }
    memo.set(key,r);return r;
  }
  let seen=mandatory===null,pos=0,rank=rankFn(count(0,k,seen));const result=[];
  for(let left=k;left>0;left--){
    let found=false;
    for(let x=1;x<=total-pos-left+1;x++){
      const next=pos+x;if(!seen&&next>mandatory)break;
      const ns=seen||next===mandatory,block=count(next,left-1,ns);
      if(rank<block){result.push(x);pos=next;seen=ns;found=true;break;}
      rank-=block;
    }
    if(!found)throw Error('cutlet unrank overflow');
  }
  return result;
}
function partialDate(sauce,c,t){
  c=BigInt(c);t=BigInt(t);
  const cache=new Map(),g=new Map([[0,F]]);
  let low=0,high=0;
  function phase(a,b){
    const key=a+','+b;
    if(!cache.has(key))cache.set(key,sauce(a,b));
    return cache.get(key);
  }
  function pick(p,b,z,n){return selection(p,b,z,BigInt(n))-1n;}
  function gate(i){
    while(high<i){const n=high+1;g.set(n,g.get(high)+42n+pick(phase(F,F+BigInt(n)),1,1,922));high=n;}
    while(low>i){const n=low-1;g.set(n,g.get(low)-42n-pick(phase(F,F+BigInt(n)),1,1,922));low=n;}
    return g.get(i);
  }
  let boundary=0;
  while(gate(boundary)<c)boundary++;
  while(gate(boundary-1)>=c)boundary--;
  const candidates=[];
  for(let o=boundary-1;c-gate(o)<=5778n;o--)
    for(let e=Math.max(boundary,o+6);gate(e)-gate(o)<=5778n;e++)candidates.push([o,e]);
  candidates.sort((a,b)=>{
    const d=(gate(a[1])-gate(a[0]))-(gate(b[1])-gate(b[0]));
    return d<0n?-1:d>0n?1:a[0]-b[0];
  });
  let [o,e]=candidates[Number(pick(phase(c,c),1,10,candidates.length))],year=5000n;
  while(t>gate(e)){
    const next=[];for(let j=e+6;gate(j)-gate(e)<=5778n;j++)next.push(j);
    const close=next[Number(pick(phase(c,gate(e)),1,11,next.length))];
    o=e;e=close;year++;
  }
  while(t<=gate(o)){
    const prev=[];for(let j=o-6;gate(o)-gate(j)<=5778n;j--)prev.push(j);
    const open=prev[Number(pick(phase(c,gate(o)),1,12,prev.length))];
    e=o;o=open;year--;
  }
  const p=phase(c,gate(o)+1n),G=e-o,L=Number(gate(e)-gate(o));
  const K=6+Number(pick(p,2,20,Math.min(17,G)-5));
  let required=null;
  for(let i=o+1;i<e;i++)if(gate(i)===c)required=i-o;
  const comp=cutletComposition(G,K,required,n=>pick(p,2,21,n));
  const cutlets=permutations(17,K,pick(p,5,22,falling(17,K)));
  let start=o,cutletIndex,dayInCutlet;
  for(let i=0;i<K;i++){
    const end=start+comp[i];
    if(t<=gate(end)){cutletIndex=cutlets[i];dayInCutlet=Number(t-gate(start));break;}
    start=end;
  }
  const min=Math.max(3,Math.ceil(L/123)),max=Math.min(47,Math.floor(L/4));
  const m=min+Number(pick(p,3,30,max-min+1));
  const monthLengths=lengths(L,m,4,123,n=>pick(p,3,31,n));
  const monthIndices=permutations(47,m,pick(p,5,33,falling(47,m)));
  return {year:year.toString(),cutletIndex,dayInCutlet,dayInYear:Number(t-gate(o)),monthLengths,monthIndices,open:gate(o).toString(),close:gate(e).toString()};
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
function verifyPartial(sauce){
  for(const [c,t,y,k,d,m,md] of vectors){
    const r=partialDate(sauce,c,t);
    if(r.year!==String(y)||r.cutletIndex!==k||r.dayInCutlet!==d)throw Error('AC.1 partial mismatch '+JSON.stringify({c,t,r,y,k,d}));
    const j=r.monthIndices.indexOf(m);
    if(j<0||r.monthLengths[j]<md)throw Error('AC.1 month feasibility mismatch');
    console.log(JSON.stringify({c,t,year:r.year,cutletIndex:r.cutletIndex,dayInCutlet:r.dayInCutlet,months:r.monthLengths.length,expectedMonthPosition:j+1,expectedMonthLength:r.monthLengths[j],monthExpectedIndex:m,monthExpectedDay:md}));
  }
  console.log('POST55_PARTIAL_DATE_PASS AC1=10/10 FIELDS=3/5 MONTHS_FEASIBILITY_ONLY WEAVE=NOT_IMPLEMENTED');
}
module.exports={selection,partialDate,verifyPartial};
if(require.main===module)verifyPartial(require('./phase_oracle.js').sauce);
