// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ድምረ፡ ክፍላት፡ በ፪፡ ንባባት።
'use strict';
const ok=(x)=>{if(!x)throw Error('E_QA')};
const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
const bytes=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
function inv(a,d){if(d===1)return 0;let r=d,s=a%d,x=0,y=1;while(s){let q=Math.floor(r/s);[r,s]=[s,r-q*s];[x,y]=[y,x-q*y]}ok(r===1);return (x%d+d)%d}
function coeff(terms){let a=terms.filter(([z,n])=>z!==0n&&n!==0).map(([z,n,d])=>{let g=gcd(n,d);return [z,n/g,d/g]});let D=1;for(const [,,d] of a)D=D/gcd(D,d)*d;return {a:a.map(([z,n,d])=>[z,n*(D/d)]),D}}
function lift(X,D,M){const d=BigInt(D),r=Number(X%d),t0=D===1?0:((D-r)*inv(Number(M%d),D))%D;const k=(X/M+BigInt(t0))/d;return BigInt(t0)-k*d}
function stream(a,D,bits){
 const W=Math.ceil(bits/8),M=(1n<<BigInt(bits))-1n;
 const inputs=a.map(([z,n])=>{let v=[];for(let i=0;i<W;i++){v.push(Number(z&255n));z>>=8n}ok(z===0n);return [v,n]});
 function scan(t,emit){let c=0;for(let i=0;i<W+5;i++){
  const mask=i<W-1?255:i===W-1?2**(bits-8*i)-1:0;
  let v=c+t*mask;for(const [p,n] of inputs)v+=(p[i]||0)*n;
  const digit=(v%256+256)%256;c=Math.floor(v/256);emit(digit,i);
 }ok(c===0)}
 let rem=0,p=1,high=0,deficit=0,far=false;
 scan(0,(v,i)=>{rem=(rem+v*p)%D;p=p*256%D;
  const k=Math.max(0,Math.min(8,bits-8*i)),mask=2**k-1;
  if(k){let c=mask-(v&mask);if(i>=4&&c)far=true;else if(i<4)deficit+=c*256**i}
  if(k<8)high+=Math.floor(v/2**k)*2**Math.max(0,8*i-bits);
 });
 ok(Number.isSafeInteger(high)&&BigInt(high)<M);
 const t0=D===1?0:((D-rem)*inv(Number(M%BigInt(D)),D))%D;
 const qM=high+(!far&&deficit<=high?1:0),t=t0-Math.floor((qM+t0)/D)*D;
 let odd=D,k=0;while(odd%2===0){odd/=2;k++}
 const I=inv(odd%256,256);let buf=0,n=0,c=0,out=0n,pos=0;
 function digit(v){const q=((v-c)*I%256+256)%256;const z=odd*q+c;ok(z%256===v);c=Math.floor(z/256);out+=BigInt(q)<<BigInt(8*pos++);}
 scan(t,v=>{buf+=v*2**n;n+=8;if(k){let s=Math.min(k,n);ok(buf%2**s===0);buf=Math.floor(buf/2**s);n-=s;k-=s}while(n>=8){digit(buf%256);buf=Math.floor(buf/256);n-=8}});
 if(n)digit(buf);ok(c===0&&out<M);return out
}
function sweep(S,L,bits){
 const M=(1n<<BigInt(bits))-1n,W=Math.ceil(bits/8),m=L.length,v=L.map(x=>x-1),y=[S];for(const x of v)y.push(y.at(-1)+x);
 const B=Array(m).fill(0n);let a=m-1,cells=0,trim=0,fixed=0,divisions=0,maxD=0,maxCoeff=0;
 function step(terms){const {a,D}=coeff(terms);if(!a.length)return 0n;let X=0n;for(const [z,n] of a){X+=z*BigInt(n);maxCoeff=Math.max(maxCoeff,n)}maxD=Math.max(maxD,D);
  let t=lift(X,D,M),num=X+t*M;ok(num>=0n&&num%BigInt(D)===0n);let q=num/BigInt(D);ok(q<M);
  trim+=2*a.reduce((s,[z])=>s+bytes(z),0)+bytes(q);fixed+=(2*a.length+1)*W;divisions++;return q
 }
 for(let d=m?y[m-1]:-1;d>=0;d--){while(a&&y[a-1]>=d)a--;const b=y[a]-d||v[a];for(let j=m-1;j>=a;j--){let x=y[j]-d;cells++;B[j]=j===m-1?(x===0?1n:step([[B[j],x+v[j],b]])):step([[B[j],x,b],[B[j+1],v[j],x+v[j]]]);}}
 return {N:B[0]??1n,trim,fixed,cells,divisions,maxD,maxCoeff}
}
function small(){let checks=0;for(const bits of [37,61,79]){const M=(1n<<BigInt(bits))-1n;for(let i=1;i<=400;i++){let d1=1+(i*37)%5778,d2=1+(i*79)%5778;if(gcd(Number(M%BigInt(d1)),d1)!==1||gcd(Number(M%BigInt(d2)),d2)!==1)continue;
 const z=i%4===0?M-1n:(BigInt(i)**7n*123456789123456789n)%M,w=i%5===0?M-2n:(BigInt(i)**5n*987654321987654321n)%M;
 const {a,D}=coeff([[z,1+i%123,d1],[w,1+i%5778,d2]]);let X=a.reduce((s,[x,n])=>s+x*BigInt(n),0n);let q=(X+lift(X,D,M)*M)/BigInt(D);ok(stream(a,D,bits)===q);checks++}}return checks}
function suite(seed){const checks=small(),records=[];for(const [S,L] of [[0,Array(47).fill(6)],[2000,Array(30).fill(123)],[0,[...Array(46).fill(123),120]]]){
 const exact=seed(S,L).N,r=[];for(const bits of [16139,16141]){const z=sweep(S,L,bits);ok(z.N===exact%((1n<<BigInt(bits))-1n));const {N,...s}=z;r.push(s)}
 records.push({S,L:S+L.reduce((a,b)=>a+b,0),trimT:4*r.reduce((a,b)=>a+b.trim,0),fixedT:4*r.reduce((a,b)=>a+b.fixed,0),rings:r});
 }return {checks,records,scope:'TRANSFER_MODEL_ONLY; NO_NATIVE_OR_ONLINE_STATE'} }
if(require.main===module)console.log('HOST_V32_FUSED_LIFT='+JSON.stringify(suite(require('./sm83_v32_diagonal_qa.js').seed)));
module.exports={suite,small,sweep,stream};
