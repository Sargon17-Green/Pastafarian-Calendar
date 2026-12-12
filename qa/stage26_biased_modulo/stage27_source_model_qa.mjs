// Qərar 11 — kiçildilmiş müstəqil mənbə modeli; Rust Native deyil.
function run(){
 const M=(1n<<127n)-1n;const mod=(a,m)=>((a%m)+m)%m;const save=(a,m)=>1+mod(a-1,m);const require=(ok,msg)=>{if(!ok)throw Error(msg)};
 function falling(n,k){let p=1n;for(let i=0;i<k;i++)p*=BigInt(n-i);return p}
 function choose(n,k){let p=1n;for(let i=1;i<=k;i++)p=p*BigInt(n-i+1)/BigInt(i);return p}
 const primes=[5,7,11,13,17,19,23,29,31,37,41,43], seals=[1,10,11,12,20,21,22,30,31,32,33];
 let jumpChecks=0,conditionalModelChecks=0,overlapDifferent=0,example=null,arbitraryChecks=0;
 for(const m of primes){
  for(const seal of seals){
   const independent=Array.from({length:m+1},()=>[0,0]),overlap=Array.from({length:m+1},()=>[0,0]);
   for(let a=1;a<=m;a++)for(let b=1;b<=m;b++){
    const f=save((a+seal+181)**2+179*b+seal,m);
    for(let c=1;c<=m;c++){const d=save((f+seal+194)**2+193*f+197*c,m)%2;independent[f][d]++}
    const d=save((f+seal+194)**2+193*f+197*b,m)%2;overlap[f][d]++;
   }
   for(let f=1;f<=m;f++){
    require(independent[f][0]===m*(m-1)/2&&independent[f][1]===m*(m+1)/2&&overlap[f][0]+overlap[f][1]===m,"Mənbə modeli");
    conditionalModelChecks++;
    if(overlap[f][1]*2!==m+1){overlapDifferent++;if(!example)example={m,seal,f,minus:overlap[f][0],plus:overlap[f][1]}}
   }
  }
  for(let n=1;n<=m;n++){const limit=Math.floor(m/n)*n;for(let f=1;f<=m;f++)for(const d of [-1,1]){
   let x=f,k=0;while(x>limit){x=1+mod(x-1+d,m);k++}
   const rank=1+(x-1)%n,fast=f<=limit?1+(f-1)%n:d===1?1:n;
   require(rank===fast&&k===(f<=limit?0:d===1?m-f+1:f-limit),"Birbaşa keçid");jumpChecks++;
  }}
 }
 for(let m=1;m<=24;m++)for(let n=1;n<=m;n++){
  const r=m%n,q=Math.floor(m/n);
  for(let plus=0;plus<=r;plus++){
   const counts=Array(n).fill(q);counts[0]+=plus;counts[n-1]+=r-plus;
   require(counts.reduce((s,x)=>s+x,0)===m,"Cəm");
   require(!(n>=3&&r>0)||counts.slice(1,-1).every(x=>x*n<m),"Daxili nəticələr");arbitraryChecks++;
  }
 }
 const N=922n,q=M/N,r=M%N;let k=0;while(k<47&&falling(47,k+1)<=M)k++;
 require(jumpChecks===16488&&conditionalModelChecks===3036&&overlapDifferent===2670&&arbitraryChecks===1073,"Tam yoxlama sayı");
 return {M:String(M),gate:{N:String(N),q:String(q),r:String(r),tailProb:Number(r)/Number(M),worstTV:Number(r*(N-1n))/Number(M*N),minTVLowerBound:Number(r*(N-2n))/Number(M*N)},maxGateGaps:Math.floor(5778/42),cutletPartitionBound:String(choose(136,16)),cutletNameBound:String(falling(17,17)),lastShortMonthName:[k,String(falling(47,k)),String(M%falling(47,k))],firstWideMonthName:[k+1,String(falling(47,k+1))],jumpChecks,conditionalModelChecks,overlapDifferent,example,arbitraryChecks};
}
console.log(JSON.stringify(run(), null, 2));
