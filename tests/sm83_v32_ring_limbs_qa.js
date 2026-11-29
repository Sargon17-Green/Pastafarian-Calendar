// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host byte-limb ring QA; not assembly or a Native timing/allocation claim.
"use strict";
function limbQA(){
 const assert=(x,m)=>{if(!x)throw Error(m)},M=(1n<<127n)-1n;
 const encode=(x,a)=>{for(let i=0;i<a.length;i++){a[i]=Number(x&255n);x>>=8n}assert(x===0n,"encode overflow")};
 const decode=a=>{let x=0n;for(let i=a.length-1;i>=0;i--)x=(x<<8n)+BigInt(a[i]);return x};
 const top=a=>{let i=a.length;while(i&&a[i-1]===0)i--;return i};
 const cmp=(a,b)=>{for(let i=Math.max(a.length,b.length)-1;i>=0;i--){let d=(a[i]||0)-(b[i]||0);if(d)return Math.sign(d)}return 0};
 const inc=(a,d)=>{let c=d;for(let i=0;i<a.length&&c;i++){let x=a[i]+c;a[i]=x&255;c=x>>8}return c};
 const isM=a=>{if(a[15]!==127)return false;for(let i=0;i<15;i++)if(a[i]!==255)return false;return true};
 const step=(d,s)=>{if(s===-1&&top(d)===0){d.fill(255);d[0]=254;d[15]=127}else{inc(d,s);if(isM(d))d.fill(0)}};
 // In-place base-256 quotient and a 16-byte remainder. No BigInt in limb operations.
 function divM(a,q,s){
  q.fill(0);let end=top(a);for(let i=end-1;i>=0;i--){let src=a[i],out=0;
   for(let b=7;b>=0;b--){let carry=(src>>b)&1;for(let j=0;j<16;j++){let x=q[j]*2+carry;q[j]=x&255;carry=x>>8}s.divBytes+=16;
    if(q[15]>=128||isM(q)){inc(q,1);q[15]&=127;out|=1<<b}
   }a[i]=out;
  }
 }
 // Low-to-high sliding original-byte window. r <- r*(2^127-1)+d.
 // The 16-byte window preserves bytes before overwriting them.
 function mulM(r,d,w,s){
  w.fill(0);let c=0;
  for(let i=0;i<r.length;i++){let j=i&15,old=r[i],sh=((w[(i+1)&15]<<7)&255)|(w[j]>>1);
   let x=sh-old+(d?d[i]||0:0)+c;w[j]=old;r[i]=x&255;c=x>>8;s.mulBytes++}
  assert(c===0,"mul carry");
 }
 function shifted(n,i,sh){let j=i-(sh>>3),b=sh&7;return (((n[j]||0)<<b)|((n[j-1]||0)>>(8-b)))&255}
 function reduce(r,n,s){
  // r < M*N+M, actually <= M*N-1 for r<N and d<M.
  // 127 quotient bits suffice. Scan only significant shifted modulus bytes.
  for(let sh=126;sh>=0;sh--){let hi=n.length+(sh>>3)+((sh&7)?1:0),rt=top(r);s.topScan+=r.length-rt+1;
   let sign=rt>hi?1:0;
   if(!sign){for(let i=Math.max(rt,hi)-1;i>=0;i--){s.compareBytes++;let z=(r[i]||0)-shifted(n,i,sh);if(z){sign=Math.sign(z);break}}}
   if(sign>=0){let c=0;for(let i=sh>>3;i<r.length;i++){let z=r[i]-shifted(n,i,sh)+c;r[i]=z&255;c=z>>8;s.subBytes++}assert(c===0,"reduce borrow")}
  }
  assert(cmp(r,n)<0,"reduce range");
 }
 function run(n,direction,lease){
  // n immutable, exact byte length. Lease includes r (n+16), q,w,d (48).
  // Caller owns zero scratch or provides an external backup; this function does not claim arbitrary-content restoration.
  let B=n.length,r=lease.subarray(0,B+16),q=lease.subarray(B+16,B+32),w=lease.subarray(B+32,B+48),d=lease.subarray(B+48,B+64);
  let s={divBytes:0,mulBytes:0,compareBytes:0,subBytes:0,topScan:0},k=0;
  // d supplied as first-1 at entry.
  r.fill(0);r.set(n);assert(inc(r,-1)===0,"N positive");
  do{divM(r,q,s);k++}while(top(r));
  r[0]=1;if(cmp(r,n)>=0)r.fill(0);
  for(let i=0;i<k;i++){mulM(r,null,w,s);reduce(r,n,s)}
  let sign=0;
  for(let j=0;j<k;j++){divM(r,q,s);let local=0;
   for(let i=15;i>=0;i--){let x=(i===15?127:i===0?254:255)-d[i]-q[i]; // M-1-d requires borrowing when low digit is 255
    // compute complement digit using borrow propagated from low byte
    if(d[0]===255&&i>0){let borrow=true;for(let t=1;t<i;t++)if(d[t]!==255){borrow=false;break}if(borrow)x--}
    if(i===0&&d[0]===255)x+=256;
    if(x){local=Math.sign(x);break}
   }
   if(local)sign=local;if(j+1<k)step(d,direction);
  }
  assert(top(r)===0,"capacity consumed");
  if(sign<0){if(direction===1)r[0]=1;else r.set(n)}
  else{for(let j=k-1;j>=0;j--){mulM(r,d,w,s);reduce(r,n,s);if(j)step(d,-direction)}assert(inc(r,1)===0,"rank overflow")}
  // q/w/d are scratch; r stays as rank until consumed by unranking.
  q.fill(0);w.fill(0);d.fill(0);
  return {r,k,rejected:sign<0,s};
 }
 function oracle(n,first,dir){let cap=M,k=1,w=0n,p=1n,d=first-1n;while(cap<n){cap*=M;k++}for(let j=0;j<k;j++){w+=p*d;p*=M;d=(d+BigInt(dir)+M)%M}let rejected=w>=cap/n*n;return {rank:rejected?(dir===1?1n:n):w%n+1n,k,rejected}}
 let seed=0x12345678;const next=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed};
 const random=bits=>{let x=0n;for(let j=0;j<bits;j+=32)x=(x<<32n)+BigInt(next());return x&((1n<<BigInt(bits))-1n)};
 let checks=0,rej=0;const examples=[];
 function test(N,first,dir,label){let B=Math.ceil(N.toString(2).length/8),n=new Uint8Array(B),mem=new Uint8Array(B+66);mem[0]=165;mem[mem.length-1]=90;let lease=mem.subarray(1,-1);const output=new Uint8Array(4334);output.fill(0x5a);if(label)for(let i=0;i<lease.length;i++)lease[i]=(i*73+19)&255;const backup=label?lease.slice():null;encode(N,n);encode(first-1n,lease.subarray(B+48,B+64));let t=Date.now(),a=run(n,dir,lease),b=oracle(N,first,dir),ms=Date.now()-t;assert(decode(a.r)===b.rank&&a.k===b.k&&a.rejected===b.rejected,"ring "+label);assert(decode(n)===N&&mem[0]===165&&mem[mem.length-1]===90,"guard");assert(lease.subarray(B+16).every(x=>x===0),"scratch zero");checks++;rej+=a.rejected?1:0;if(label)examples.push({label,B,k:a.k,rejected:a.rejected,ms,...a.s});a.r.fill(0);assert(lease.every(x=>x===0),"lease clear after rank consume");if(backup){lease.set(backup);assert(lease.every((v,i)=>v===backup[i])&&output.every(x=>x===0x5a)&&mem[0]===165&&mem[mem.length-1]===90,"external backup restore/output guard")}}
 for(let i=0;i<120;i++){let N=1n+random(1+next()%600),first=1n+random(127)%M;test(N,first,i%2?1:-1,"")}
 for(const N of [1n,2n,M-1n,M,M+1n,M*M-1n,M*M,M*M+1n])for(const first of [1n,2n,256n,257n,M-1n,M])for(const dir of [-1,1])test(N,first,dir,"");
 test((1n<<4095n)+12345n,M-123n,-1,"4096 bits");
 // Full conservative bound, not an actual AC.1 structure.
 test(47n**5778n,M-1234567n,1,"47^5778");
 test(47n**5778n,M/2n,-1,"47^5778 accepted");
 return {checks,rej,examples,rawBoundBytes:2*Math.ceil((47n**5778n).toString(2).length/8)+64,packedOutputBytes:Math.ceil(5778*6/8),externalBackupBytes:Math.ceil((47n**5778n).toString(2).length/8)+64};
}
console.log('HOST_V32_RING_LIMBS='+JSON.stringify(limbQA()));
