// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only full-word ring arithmetic. No Native cycle/allocation claim.
"use strict";
function qa(actual,flow){
 const M=(1n<<127n)-1n,assert=(x,m)=>{if(!x)throw Error(m)};
 const enc=(x,a)=>{for(let i=0;i<a.length;i++){a[i]=Number(x&255n);x>>=8n}assert(!x,"overflow")};
 const dec=a=>{let x=0n;for(let i=a.length-1;i>=0;i--)x=(x<<8n)+BigInt(a[i]);return x};
 function run(n,first,dir,lease){
  const B=n.length,r=lease.subarray(0,B+16),w=lease.subarray(B+16,B+32),d=lease.subarray(B+32,B+48),q=lease.subarray(B+48,B+64),capq=lease.subarray(B+64,B+80);
  const s={mul:0,cmp:0,sub:0,digit:0,shift:0};let k=0;
  function cmp(a,b){for(let i=Math.max(a.length,b.length)-1;i>=0;i--){s.cmp++;let z=(a[i]||0)-(b[i]||0);if(z)return Math.sign(z)}return 0}
  function inc(a,c){for(let i=0;i<a.length&&c;i++){s.digit++;let x=a[i]+c;a[i]=x&255;c=x>>8}return c}
  function step(sgn){if(sgn<0&&d.every(x=>x===0)){d.fill(255);d[0]=254;d[15]=127}else{assert(inc(d,sgn)===0,"digit carry");if(d[15]===127&&d.subarray(0,15).every(x=>x===255))d.fill(0)}}
  function mul(add){w.fill(0);let c=0;for(let i=0;i<r.length;i++){let j=i&15,old=r[i],sh=((w[(i+1)&15]<<7)&255)|(w[j]>>1);let x=sh-old+(add?(d[i]||0):0)+c;w[j]=old;r[i]=x&255;c=x>>8;s.mul++}assert(c===0,"mul carry")}
  // Exactly 127 quotient bits: M^k/N <= M, W < M^k.
  // Shifted modulus byte computed on demand, no third long buffer.
  function divN(){q.fill(0);for(let sh=126;sh>=0;sh--){let off=sh>>3,b=sh&7;const at=i=>{s.shift++;let j=i-off;return (((n[j]||0)<<b)|((n[j-1]||0)>>(8-b)))&255};let sign=0;
   for(let i=r.length-1;i>=off;i--){s.cmp++;let x=r[i]-at(i);if(x){sign=Math.sign(x);break}}
   if(!sign)for(let i=off-1;i>=0;i--){s.cmp++;if(r[i]){sign=1;break}}
   if(sign>=0){let c=0;for(let i=off;i<r.length;i++){s.sub++;let x=r[i]-at(i)+c;r[i]=x&255;c=x>>8}assert(c===0,"borrow");q[off]|=1<<b}
  }assert(cmp(r,n)<0,"remainder")}
  r.fill(0);r[0]=1;do{mul(false);k++}while(cmp(r,n)<0);
  divN();capq.set(q);
  // Construct W from most significant digit, using the same buffer as capacity.
  r.fill(0);d.set(first);for(let i=1;i<k;i++)step(dir);
  for(let i=k-1;i>=0;i--){mul(true);if(i)step(-dir)}
  divN();const rejected=cmp(q,capq)>=0;
  if(rejected){r.fill(0);if(dir===1)r[0]=1;else r.set(n)}else assert(inc(r,1)===0,"rank overflow");
  w.fill(0);d.fill(0);q.fill(0);capq.fill(0);return {r,k,rejected,s};
 }
 function oracle(n,first,dir){let cap=M,k=1,w=0n,p=1n,d=first-1n;while(cap<n){cap*=M;k++}for(let j=0;j<k;j++){w+=p*d;p*=M;d=(d+BigInt(dir)+M)%M}let rejected=w>=cap/n*n;return {rank:rejected?(dir===1?1n:n):w%n+1n,k,rejected}}
 let checks=0,rejections=0,seed=12345;const examples=[];const next=()=>seed=(Math.imul(seed,1664525)+1013904223)>>>0;
 function random(bits){let x=0n;for(let i=0;i<bits;i+=32)x=(x<<32n)+BigInt(next());return x&((1n<<BigInt(bits))-1n)}
 function test(N,F,dir,label,expected){const B=Math.ceil(N.toString(2).length/8),n=new Uint8Array(B),mem=new Uint8Array(B+82);mem[0]=165;mem[mem.length-1]=90;const lease=mem.subarray(1,-1),first=new Uint8Array(16);enc(N,n);enc(F-1n,first);
  for(let i=0;i<lease.length;i++)lease[i]=(i*73+19)&255;const backup=lease.slice(),out=new Uint8Array(4334);out.fill(90);
  let t=Date.now(),a=run(n,first,dir,lease),b=oracle(N,F,dir);assert(dec(a.r)===b.rank&&a.k===b.k&&a.rejected===b.rejected,"oracle "+label);
  if(expected)assert(b.rank===BigInt(expected.v32Rank)&&a.k===expected.digits,"actual log");
  assert(dec(n)===N&&lease.subarray(B+16).every(x=>x===0),"immutable/scratch");let ms=Date.now()-t;checks++;rejections+=a.rejected?1:0;
  if(label)examples.push({label,B,k:a.k,rejected:a.rejected,ms,...a.s,visits:Object.values(a.s).reduce((x,y)=>x+y,0)});
  lease.set(backup);assert(lease.every((x,i)=>x===backup[i])&&out.every(x=>x===90)&&mem[0]===165&&mem[mem.length-1]===90,"backup/guards");
 }
 for(let i=0;i<240;i++)test(1n+random(1+next()%1200),1n+random(127)%M,i%2?1:-1,"");
 for(const N of [1n,2n,M-1n,M,M+1n,M*M-1n,M*M,M*M+1n])for(const F of [1n,2n,256n,257n,M-1n,M])for(const dir of [-1,1])test(N,F,dir,"");
 for(const [F,dir] of [[M-1234567n,1],[M/2n,-1]])test(47n**5778n,F,dir,"47^5778 "+dir);
 for(const v of actual){const f=flow(v.c,v.open+1);test(BigInt(v.v32Count),f.first,f.step,"actual L"+(v.close-v.open),v)}
 return {checks,rejections,examples,rawBytes:2*4012+80,backupBytes:4092,outputBytes:4334,firstInputBytes:16};
}
const M=(1n<<127n)-1n;const mod=(x,m)=>((x%m)+m)%m;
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

if(typeof require!=="undefined"&&require.main===module){const raw=require('fs').readFileSync(0,'utf8').trim();const actual=raw?JSON.parse(raw):[];if(actual.length!==0&&actual.length!==6)throw Error('expected six actual structures');console.log('HOST_V32_FULL_RING='+JSON.stringify(qa(actual,flow)));}
