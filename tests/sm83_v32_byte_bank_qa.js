// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only byte-level segmented SRAM QA; not native allocator/timing.
"use strict";
function bankSuite() {
 const eq=(x,m)=>{if(!x)throw Error(m)};
 const C=(n,k)=>{if(k<0||k>n)return 0n;let a=1n;k=Math.min(k,n-k);for(let i=1;i<=k;i++)a=a*BigInt(n-k+i)/BigInt(i);return a};
 const bytes=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
 const B=8192, rank=4028, out=4334, capacity=13*B-rank-out;
 let checks=0, crossing=0, switches=0, bytePairs=0;
 class Pool {
   constructor(){this.mem=Array.from({length:16},()=>new Uint8Array(B).fill(165));this.owner=Array(16).fill(0);this.owner.fill(2,0,3);this.selected=0}
   alloc(id,n){if(!Number.isInteger(id)||id<1||id>253||!Number.isInteger(n)||n<1||n>13)return 2;
     if(this.owner.includes(id+2))return 3;let free=this.owner.map((x,i)=>x===0?i:-1).filter(i=>i>=3);
     if(free.length<n)return 1;for(const i of free.slice(0,n)){this.mem[i].fill(0);this.owner[i]=id+2}return 0}
   select(id,index){if(!Number.isInteger(id)||id<1||id>253||!Number.isInteger(index)||index<0||index>=13)return 2;
     let banks=this.owner.map((x,i)=>x===id+2?i:-1).filter(i=>i>=3);if(index>=banks.length)return 3;
     if(this.selected!==banks[index])switches++;this.selected=banks[index];return 0}
   release(id){if(!Number.isInteger(id)||id<1||id>253)return 2;let found=false;
     for(let i=3;i<16;i++)if(this.owner[i]===id+2){this.mem[i].fill(0);this.owner[i]=0;found=true}
     if(found)this.selected=0;return found?0:3}
 }
 // Three owners. Scratch may address only tails of rank/output leases and
 // full scratch leases. Each segment resolves by owner and logical index.
 function arena(p){let seg=[[41,0,rank,B-rank],[42,0,out,B-out],...Array.from({length:11},(_,i)=>[43,i,0,B])];
   let pos=0;const map=seg.map(([id,i,offset,n])=>{let s={id,i,offset,n,start:pos};pos+=n;return s});
   eq(pos===capacity,"capacity");let used=0;
   function addr(a){eq(Number.isInteger(a)&&a>=0&&a<capacity,"arena address");
     let s=map.find(x=>a>=x.start&&a<x.start+x.n);eq(p.select(s.id,s.i)===0,"owner resolution");return [p.mem[p.selected],s.offset+a-s.start]}
   function get(a){let [m,i]=addr(a);return m[i]}
   function set(a,v){eq(Number.isInteger(v)&&v>=0&&v<256,"byte");let [m,i]=addr(a);m[i]=v}
   function slot(n){eq(Number.isInteger(n)&&n>=0&&used+n<=capacity,"slot extent");let s={a:used,n};used+=n;
     if(n&&map.filter(x=>s.a<x.start+x.n&&s.a+n>x.start).length>1)crossing++;
     return s}
   return {get,set,slot,used:()=>used};
 }
 function write(a,s,v){eq(v>=0n,"negative");for(let i=0;i<s.n;i++){a.set(s.a+i,Number(v&255n));v>>=8n}eq(v===0n,"write overflow")}
 function read(a,s){let v=0n;for(let i=s.n-1;i>=0;i--)v=(v<<8n)+BigInt(a.get(s.a+i));return v}
 function addmul(a,d,x,y){eq(d.a+d.n<=x.a||x.a+x.n<=d.a,"alias x");eq(d.a+d.n<=y.a||y.a+y.n<=d.a,"alias y");
   // direct schoolbook MAC, no full product temporary; zero limbs skipped.
   for(let i=0;i<x.n;i++){let u=a.get(x.a+i);if(!u)continue;let carry=0;
     for(let j=0;j<y.n;j++){let k=i+j,v=u*a.get(y.a+j)+carry+(k<d.n?a.get(d.a+k):0);bytePairs++;
       if(k>=d.n)eq(v===0,"MAC overflow");else a.set(d.a+k,v&255);carry=v>>>8}
     let k=i+y.n;while(carry){eq(k<d.n,"carry overflow");let v=a.get(d.a+k)+carry;a.set(d.a+k,v&255);carry=v>>>8;k++}}
 }
 function scale(a,s,num,den){let carry=0;for(let i=0;i<s.n;i++){let v=a.get(s.a+i)*num+carry;a.set(s.a+i,v&255);carry=v>>>8}eq(carry===0,"scale overflow");
   let r=0;for(let i=s.n-1;i>=0;i--){let v=r*256+a.get(s.a+i);a.set(s.a+i,Math.floor(v/den));r=v%den}eq(r===0,"inexact division")}
 function setup(){let p=new Pool();eq(p.alloc(41,1)===0&&p.alloc(42,1)===0&&p.alloc(43,11)===0,"leases");
   p.mem[3].fill(0xA6,0,rank);p.mem[4].fill(0x5B,0,out);return [p,arena(p)]}
 function clean(p){eq(p.mem[3].subarray(0,rank).every(x=>x===0xA6),"rank immutable");eq(p.mem[4].subarray(0,out).every(x=>x===0x5B),"output immutable");
   // The published output owner cannot be released: explicitly scrub its tail.
   eq(p.select(42,0)===0,"output tail owner");
   p.mem[p.selected][out]=0xC7; // ensure the scrub assertion is not vacuous
   for(let i=out;i<B;i++)p.mem[p.selected][i]=0;
   eq(p.mem[4].subarray(out).every(x=>x===0),"retained output tail scrub");
   eq(p.release(41)===0&&p.release(43)===0&&p.selected===0,"release");
   eq(p.mem[3].every(x=>x===0)&&p.mem.slice(5).every(b=>b.every(x=>x===0)),"scratch scrub");
   eq(p.owner[4]===44&&p.mem[4].subarray(0,out).every(x=>x===0x5B),"output survives");
   eq(p.mem.slice(0,3).every(b=>b.every(x=>x===165)),"reserved untouched");checks++}
 // Count slot allocation at every number of pending labels. Count-phase only.
 let peak=0;
 for(let m=0;m<=47;m++){let [p,a]=setup(),S=123*(47-m),P=1n,T=S,prod=1n;
   for(let j=1;j<=47-m;j++)P*=C(123*j-1,122);
   a.slot(bytes(P));a.slot(4012);a.slot(4012);a.slot(1024);
   for(let j=0;j<m;j++){T+=123;prod*=C(T-1,122);a.slot(bytes(prod));a.slot(bytes(C(T-2,121))+2)}
   peak=Math.max(peak,a.used());clean(p)}
 // Exact streamed count using physical byte reads/writes and a separate row oracle.
 function row(S,L){let T=S,v=Array(T+1).fill(1n);
   for(const r of L){let next=Array(T+r+1).fill(0n),sum=0n;
     // v represents cumulative completions as a function of allowed first position.
     // Independent explicit insertion sums with preceding prefix constraints.
     for(let k=1;k<=T+r;k++){let p=v[Math.min(k-1,v.length-1)];if(r===1){if(k===T+r)sum+=p}
       else if(k<=T+1)sum+=p*C(T+r-k-1,r-2);next[k]=sum}
     T+=r;v=next}
   return v[T]}
 function count(S,L){let [p,a]=setup(),T=S,prod=1n;
   const slots=L.map(r=>{let start=T;T+=r;prod*=C(T-1,r-1);let z=r===1?0n:C(T-2,r-2);
     let v=a.slot(bytes(prod)),c=a.slot(bytes(z)+2);write(a,c,z);return {start,T,r,v,c}});
   let one=a.slot(1);write(a,one,1n);
   for(let k=1;k<=T;k++)for(let j=slots.length-1;j>=0;j--){let x=slots[j],v=j?slots[j-1].v:one;
     if(x.r===1){if(k===x.T)addmul(a,x.v,v,one);continue}
     if(k>x.start+1)continue;addmul(a,x.v,v,x.c);
     if(k<x.start+1)scale(a,x.c,x.start+1-k,x.T-1-k)}
   let result=read(a,slots[slots.length-1].v);clean(p);return result}
 let small=0;
 for(let m=1;m<=4;m++){function gen(L){if(L.length<m){for(let r=1;r<=3;r++)gen([...L,r]);return}
   for(let S=0;S<=4;S++){eq(count(S,L)===row(S,L),"row differential");small++}}gen([])}
 // Explicit multiset word enumeration independent of insertion recurrence.
 let enumeration=0;
 for(let m=1;m<=3;m++){function gen(L){if(L.length<m){for(let r=1;r<=3;r++)gen([...L,r]);return}
   let rem=L.slice(),word=[],N=0n;function walk(){if(word.length===L.reduce((x,y)=>x+y,0)){
     let first=word.map((_,i)=>i).filter(i=>word.indexOf(word[i])===i).map(i=>word[i]);
     let last=word.map((_,i)=>i).filter(i=>word.lastIndexOf(word[i])===i).map(i=>word[i]);
     if(first.every((x,i)=>x===i)&&last.every((x,i)=>x===i))N++;return}
     for(let i=0;i<m;i++)if(rem[i]){rem[i]--;word.push(i);walk();word.pop();rem[i]++}}
   walk();eq(count(0,L)===N,"literal enumeration");enumeration++}gen([])}
 // Wide MAC across actual physical segments, including carry across boundaries.
 let wide=0;
 for(let j=0;j<8;j++){let [p,a]=setup();a.slot(4100+j*9);let x=a.slot(4012),y=a.slot(97),d=a.slot(4110);
   let X=(1n<<BigInt(8*(4012-j)))-1n,Y=(1n<<BigInt(8*(97-j)))-1n,D=(1n<<BigInt(8*4000))-1n;
   write(a,x,X);write(a,y,Y);write(a,d,D);addmul(a,d,x,y);eq(read(a,d)===D+X*Y,"wide MAC");clean(p);wide++}
 // Allocator failure and non-contiguous mapping.
 let p=new Pool();eq(p.alloc(10,2)===0&&p.alloc(11,2)===0&&p.alloc(12,2)===0,"fragment setup");
 eq(p.release(11)===0&&p.alloc(13,4)===0,"fragment alloc");
 eq(p.select(13,0)===0&&p.selected===5&&p.select(13,2)===0&&p.selected===9,"fragment mapping");
 let before=p.owner.slice(),selected=p.selected;eq(p.alloc(13,1)===3&&p.alloc(14,13)===1&&p.select(13,12)===3,"failure");
 eq(before.every((x,i)=>x===p.owner[i])&&selected===p.selected,"failure atomicity");
 return {small,enumeration,wide,checks,crossing,switches,bytePairs,peak,capacity,slack:capacity-peak,scope:"byte-level Host model, count-phase layout only; no full-size MAC count or Native timing"};
}
if(typeof require!=="undefined"&&require.main===module)console.log("HOST_V32_BANK_QA="+JSON.stringify(bankSuite()));
