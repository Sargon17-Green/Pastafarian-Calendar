// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ዕቃቤ፡ ተረፋት፡ ለ፪፡ ክፍላት።
'use strict';
const ok=x=>{if(!x)throw Error('E_QA')};
const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
const bytes=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
function inv(a,d){if(d===1)return 0;let r=d,s=a%d,x=0,y=1;while(s){let q=Math.floor(r/s);[r,s]=[s,r-q*s];[x,y]=[y,x-q*y]}ok(r===1);return (x%d+d)%d}
function plan(v,y,d,j,a){
 const x=y[j]-d,b=y[a]-d||v[a];
 if(j===v.length-1&&x===0)return {D:1,terms:[]};
 let raw=j===v.length-1?[[j,x+v[j],b]]:[[j,x,b],[j+1,v[j],x+v[j]]];
 raw=raw.filter(([,n])=>n!==0).map(([i,n,d])=>{let g=gcd(n,d);return [i,n/g,d/g]});
 let D=1;for(const [,,d] of raw)D=D/gcd(D,d)*d;
 return {D,terms:raw.map(([i,n,d])=>[i,n*(D/d)])}
}
function metadata(z,ds,bits){const shift=Math.max(0,bits-64);return {top:z>>BigInt(shift),width:bytes(z),res:ds.map(D=>[D,Number(z%BigInt(D))])}}
function fromDigits(z,ds,bits){
 let r=ds.map(()=>0n),p=ds.map(()=>1n),i=0,top=0n,shift=Math.max(0,bits-64);
 while(z){let b=z&255n;z>>=8n;for(let k=0;k<ds.length;k++){const D=BigInt(ds[k]);r[k]=(r[k]+b*p[k])%D;p[k]=p[k]*256n%D}
 const off=8*i-shift;if(off>=0)top|=b<<BigInt(off);else if(off>-8)top|=b>>BigInt(-off);i++}
 return {top,width:i,res:ds.map((D,k)=>[D,Number(r[k])])}
}
function digitQuotient(terms,D,t,bits){
 const W=Math.ceil(bits/8),z=terms.map(([v,n])=>[v,n]);let odd=D,k=0;while(odd%2===0){odd/=2;k++}const I=inv(odd%256,256);
 let nc=0,dc=0,buf=0,bn=0,out=0n,pos=0;
 function emit(b){let q=((b-dc)*I%256+256)%256,w=odd*q+dc;ok(w%256===b);dc=Math.floor(w/256);out|=BigInt(q)<<BigInt(8*pos++)}
 for(let i=0;i<W+6;i++){const mask=i<W-1?255:i===W-1?2**(bits-8*i)-1:0;let n=nc+t*mask;for(const p of z){n+=Number(p[0]&255n)*p[1];p[0]>>=8n}
 const b=(n%256+256)%256;nc=Math.floor(n/256);buf+=b*2**bn;bn+=8;if(k){let s=Math.min(k,bn);ok(buf%2**s===0);buf=Math.floor(buf/2**s);bn-=s;k-=s}while(bn>=8){emit(buf%256);buf=Math.floor(buf/256);bn-=8}}
 if(bn)emit(buf);ok(nc===0&&dc===0&&z.every(p=>p[0]===0n));return out
}
function sweep(S,L,bits,stream=false){
 const m=L.length,v=L.map(x=>x-1),y=[S];for(const x of v)y.push(y.at(-1)+x);
 const M=(1n<<BigInt(bits))-1n,W=Math.ceil(bits/8),shift=BigInt(Math.max(0,bits-64)),B=Array(m).fill(0n),meta=Array(m).fill(null);
 let a=m-1,cells=0,data=0,metadataIO=0,fallback=0,fallbackBytes=0,maxD=0,maxCoeff=0,streamChecks=0;
 const metaBytes=18; // 2*4 + 8 + 2; D determined by schedule
 for(let d=m?y[m-1]:-1;d>=0;d--){
 while(a&&y[a-1]>=d)a--;let na=a;while(na&&y[na-1]>=d-1)na--;
 for(let j=m-1;j>=a;j--){
  const {D,terms}=plan(v,y,d,j,a),bd=BigInt(D);maxD=Math.max(maxD,D);let q;
  if(!terms.length)q=1n;else{
   let X=0n,A=0n,coef=0n,R=0n,inputBytes=0;
   for(const [i,n] of terms){maxCoeff=Math.max(maxCoeff,n);let z=B[i],p=meta[i];ok(p!==null);const item=p.res.find(t=>t[0]===D);ok(item!==undefined);const N=BigInt(n);X+=z*N;A+=p.top*N;coef+=N;R=(R+BigInt(item[1])*N)%bd;inputBytes+=p.width;metadataIO+=metaBytes}
   ok(R===X%bd);
   const low=(A<<shift)/M,high=shift===0n?low:(((A+coef)<<shift)-1n)/M;
   let floor=low;if(low!==high){fallback++;fallbackBytes+=inputBytes;floor=X/M}
   ok(floor===X/M);
   const t0=D===1?0:((D-Number(R))*inv(Number(M%bd),D))%D;
   const t=BigInt(t0)-((floor+BigInt(t0))/bd)*bd;
   const num=X+t*M;ok(num>=0n&&num%bd===0n);q=num/bd;ok(q<M);
   if(stream){ok(digitQuotient(terms.map(([i,n])=>[B[i],n]),D,Number(t),bits)===q);streamChecks++}
   data+=inputBytes;
  }
  data+=bytes(q);metadataIO+=metaBytes;cells++;
  const ds=[];if(j>a)ds.push(plan(v,y,d,j-1,a).D);if(d>0)ds.push(plan(v,y,d-1,j,na).D);
  const p=metadata(q,ds,bits);
  if(stream){const p2=fromDigits(q,ds,bits);ok(p.top===p2.top&&p.width===p2.width&&p.res.every((x,k)=>x[1]===p2.res[k][1]))}
  B[j]=q;meta[j]=p;
 }}
 const slots=S===0?Math.max(0,m-1):m;
 return {N:B[0]??1n,cells,data,metadataIO,fallback,fallbackBytes,maxD,maxCoeff,streamChecks,modelBytes:slots*(W+metaBytes)+W+141+64};
}
function suite(seed,actual=[]){
 let digitChecks=0,records=[];for(let i=0;i<24;i++){let L=Array.from({length:2+i%5},(_,j)=>2+(i*7+j*5)%9),S=i%4;
 for(const bits of [16139,16141]){let r=sweep(S,L,bits,true);ok(r.N===seed(S,L).N%((1n<<BigInt(bits))-1n));digitChecks+=r.streamChecks}}
 const cases=[[0,Array(47).fill(6),null],[2000,Array(30).fill(123),null],[0,[...Array(46).fill(123),120],null],...actual.map(x=>[0,x.lengths,BigInt(x.count)])];
 for(const [S,L,expected] of cases){const N=expected??seed(S,L).N,rr=[];for(const bits of [16139,16141]){const {N:r,...v}=sweep(S,L,bits);ok(r===N%((1n<<BigInt(bits))-1n));rr.push(v)}
 const dataT=4*rr.reduce((a,b)=>a+b.data+b.fallbackBytes,0),metadataT=4*rr.reduce((a,b)=>a+b.metadataIO,0);records.push({S,L:S+L.reduce((a,b)=>a+b,0),dataT,metadataT,transferT:dataT+metadataT,rings:rr})}
 return {digitChecks,records,scope:'MODEL_ONLY; NO_FULL_STREAM_OR_ONLINE_UNRANK_OR_NATIVE'}
}
if(require.main===module){const actual=process.argv[2]?JSON.parse(require('node:fs').readFileSync(process.argv[2],'utf8')).actualPaths:[];console.log('HOST_V32_LOOKAHEAD='+JSON.stringify(suite(require('./sm83_v32_diagonal_qa.js').seed,actual)))}
module.exports={suite,sweep};
