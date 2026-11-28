// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// V32 reverse scaled-prefix recurrence, Host-only QA. General non-singleton blocks.
// Reverse lengths r_1..r_m, T_i=sum_{h<=i}r_h. D_1(1)=1, zero elsewhere.
// P_j(k)=sum_{p<k}D_j(p), w_i(k)=C(T_i-k-1,r_i-2) on 1<=k<=T_(i-1)+1,
// zero above that support. D_j(k)=P_(j-1)(k)*w_j(k) for j>=2.
// W(k)=C(S+T_m-k,T_m-k). Answer=sum_k D_m(k)*W(k).
// B_j(k)=P_j(k)*W(k)*product_{i>j}w_i(k). At k=2 only B_1 can be nonzero.
// P_j(k+1)=P_j(k)+D_j(k) so B_j(k+1)=(B_j(k)+B_(j-1)(k))
// times all suffix weight ratios, and W(k+1)/W(k); B_1 has no addition.
// w_i ratio=(T_(i-1)+1-k)/(T_i-1-k); W ratio=(T_m-k)/(S+T_m-k).
// Each individual ratio is exact since the old factor divides the scaled integer.
// Descending j preserves the old lower prefix. At the support boundary set zero;
// weights never revive. P_j plateaus past its support. Singletons split blocks.
// m-1 scaled accumulators, O(m^2 L) scalar pairs worst case, O(m) initial wide
// products. This is not a universal speedup; compare bit proxies, not CPU cycles.
// Proxy for scalar product/division: b(x)*b(n)+b(x*n)*b(d); wide: b(x)*b(y).
// Slot bits are sampled sums of persistent payloads, NOT allocation/peak heap.
// Whole-word path measures suffix calls only; not rank/unrank or Native execution.
// Candidate policy tests ONLY four-label blocks with S>=32; existing triple untouched.
function scaledSuite(prior){
"use strict";
const assert=(v,m)=>{if(!v)throw Error(m)},sum=L=>L.reduce((a,b)=>a+b,0),bits=x=>x===0n?0:x.toString(2).length;
function fresh(){return {scalar:0,wide:0,add:0,scalarBitProxy:0,wideBitProxy:0,addBitProxy:0,maxBits:0,slots:0,slotBits:0}}
function add(x,y,s){s.add++;s.addBitProxy+=Math.max(bits(x),bits(y));return x+y}
function ratio(x,n,d,s){if(x===0n||n===0)return 0n;if(n===d)return x;const z=x*BigInt(n),q=BigInt(d);assert(d>0&&z%q===0n,"ratio "+n+"/"+d);s.scalar++;s.scalarBitProxy+=bits(x)*bits(BigInt(n))+bits(z)*bits(q);s.maxBits=Math.max(s.maxBits,bits(z));return z/q}
function mul(x,y,s){s.wide++;s.wideBitProxy+=bits(x)*bits(y);const z=x*y;s.maxBits=Math.max(s.maxBits,bits(z));return z}
function C(n,k,s){if(k<0||k>n)return 0n;k=Math.min(k,n-k);let z=1n;for(let i=1;i<=k;i++)z=ratio(z,n-k+i,i,s);return z}
function scaled(S,L,s){
 const m=L.length;if(!m)return 1n;if(m===1)return C(S+L[0]-1,L[0]-1,s);
 const r=L.slice().reverse(),T=[0];for(const x of r)T.push(T[T.length-1]+x);
 let B=Array(m).fill(0n),out=0n;B[1]=C(S+T[m]-2,T[m]-2,s);
 for(let i=2;i<=m;i++)B[1]=mul(B[1],C(T[i]-3,r[i-1]-2,s),s);
 s.slots=Math.max(s.slots,m+1);
 for(let k=2;k<=T[m-1]+1;k++){
  out=add(out,B[m-1],s);s.slotBits=Math.max(s.slotBits,bits(out)+B.reduce((a,x)=>a+bits(x),0));
  if(k===T[m-1]+1)break;
  for(let j=m-1;j>=1;j--){
   if(j>1)B[j]=add(B[j],B[j-1],s);
   if(!B[j])continue;
   for(let i=j+1;i<=m;i++){
    if(k>=T[i-1]+1){B[j]=0n;break}
    B[j]=ratio(B[j],T[i-1]+1-k,T[i]-1-k,s);
   }
   if(B[j])B[j]=ratio(B[j],T[m]-k,S+T[m]-k,s);
  }
 }
 return out;
}
function count(S,L,s){assert(Number.isInteger(S)&&S>=0&&L.length<=47&&S+sum(L)<=5778&&L.every(r=>Number.isInteger(r)&&r>=1&&r<=123),"domain");let block=[],v=1n;for(const r of [...L,1]){if(r===1){v=mul(v,scaled(S,block,s),s);S=0;block=[]}else block.push(r)}return v}
function forward(S,L,s){let row=[],total=1n,has=false;for(const r of L){let T=S+r;if(r===1){row=Array(T+1).fill(0n);row[T]=total;S=T;has=true;continue}
 let prefix=has?0n:total,z=C(T-2,r-2,s),next=0n,old=0n;row.length=T+1;for(let k=1;k<=S+1;k++){if(has)prefix=add(prefix,old,s);old=row[k]||0n;row[k]=mul(prefix,z,s);next=add(next,row[k],s);if(k<=S)z=ratio(z,T-k-1-(r-2),T-k-1,s)}row.fill(0n,S+2);s.slots=Math.max(s.slots,row.length);s.slotBits=Math.max(s.slotBits,row.reduce((a,x)=>a+bits(x),0));total=next;has=true;S=T}return total}
function check(S,L){const a=fresh(),b=fresh(),t=Date.now(),x=count(S,L,a),ms=Date.now()-t,y=forward(S,L,b);assert(x===y&&x===prior.suffix(S,L,0,{slots:0,ops:0}),"count "+S+"/"+L);return {S,labels:L.length,length:S+sum(L),countBits:bits(x),scaled:a,forward:b,ms}}
let cases=0;for(let S=0;S<=6;S++)for(let a=1;a<=4;a++)for(let b=1;b<=4;b++)for(let c=1;c<=4;c++)for(let d=1;d<=4;d++){check(S,[a,b,c,d]);cases++}
let seed=1234567;function next(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n}
for(let i=0;i<180;i++){const L=Array.from({length:2+next(7)},()=>1+next(9));check(next(18),L);cases++}
const large=[check(5286,[123,123,123,123]),check(0,[123,123,123,123]),check(0,Array(47).fill(6)),check(0,Array(47).fill(4))];
const paths=[];for(const late of [false,true]){const L=Array(47).fill(6),w=[];for(let i=0;i<47;i+=late?24:47){const end=Math.min(47,i+(late?24:47));for(let j=i;j<end;j++)w.push(j);for(let j=i;j<end;j++)for(let k=1;k<6;k++)w.push(j)}let S=0,u=0,counts=0,tail=0,base=fresh(),candidate=fresh();for(const j of w){if(S){const U=L.slice(u),a=fresh(),b=fresh(),x=forward(S-1,U,a),use=U.length===4&&S>=32,y=use?count(S-1,U,b):x;assert(x===y,"path");if(use)tail++;for(const k of ["scalar","wide","add","scalarBitProxy","wideBitProxy","addBitProxy"]){base[k]+=a[k];candidate[k]+=(use?b:a)[k]}counts++}if(j===u){S+=L[u++]-1}else S--}assert(S===0&&u===47,"path terminal");paths.push({late,counts,tail,base,candidate})}
return {cases,large,paths};
}
if(typeof require!=="undefined"&&require.main===module){const fs=require("fs"),path=require("path");const prior=new Function(fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"),"utf8")+"\nreturn optimizedSuite(true);")();console.log("HOST_V32_SCALED_PREFIX="+JSON.stringify(scaledSuite(prior)));}
