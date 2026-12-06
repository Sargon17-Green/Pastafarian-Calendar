// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only non-padded rectangular difference schedule profile. No native claim.
'use strict';
function suite(){
 const bytes=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
 const mask=n=>(1n<<BigInt(8*n))-1n;
 const abs=x=>x<0n?-x:x;
 const memo=new Map();
 // Rectangular unpadded bound; each block's actual last width is charged.
 function plan(a,b){
   if(a<b)[a,b]=[b,a];if(!b)return {cost:0,h:0,block:false};
   if(b<=4)return {cost:a*b,h:0,block:false};
   const key=a*8192+b;if(memo.has(key))return memo.get(key);
   let q={cost:a*b,h:0,block:false};
   if(a>2*b){const k=Math.floor(a/b),r=a%b,c=k*plan(b,b).cost+plan(r,b).cost;if(c<q.cost)q={cost:c,h:b,block:true};}
   else {const h=Math.ceil(a/2),al=Math.min(a,h),ah=Math.max(0,a-h),bl=Math.min(b,h),bh=Math.max(0,b-h);
     const c=plan(al,bl).cost+plan(ah,bh).cost+plan(Math.max(al,ah),Math.max(bl,bh)).cost;
     if(c<q.cost)q={cost:c,h,block:false};}
   memo.set(key,q);return q;
 }
 function product(x,y,a,b){
   if(a<b)return product(y,x,b,a);
   if(!b)return 0n;
   const p=plan(a,b);
   if(!p.h)return x*y;
   const h=p.h,m=mask(h),s=BigInt(8*h);
   if(p.block){let z=0n;for(let k=0;k<a;k+=h){z+=product((x>>BigInt(8*k))&m,y,Math.min(h,a-k),b)<<BigInt(8*k);}return z;}
   const x0=x&m,x1=x>>s,y0=y&m,y1=y>>s,d=x0-x1,e=y1-y0;
   const lo=product(x0,y0,h,Math.min(h,b)),hi=product(x1,y1,a-h,Math.max(0,b-h));
   const mid=product(abs(d),abs(e),Math.max(h,a-h),Math.max(Math.min(h,b),Math.max(0,b-h)));
   return lo+((lo+hi+((d<0n)!==(e<0n)?-mid:mid))<<s)+(hi<<(2n*s));
 }
 let checks=0;for(const a of [1,2,4,5,7,8,9,15,16,17,31,33,65,129,257,4012])for(const b of [1,4,5,7,9,16,33,65,129,256])for(const [x,y] of [[mask(a),mask(b)],[mask(a)>>3n,mask(b)>>7n],[1n,mask(b)],[0n,mask(b)],[mask(a)&0x123456789abcdefn,mask(b)&0xfedcba987654321n]]){if(product(x,y,a,b)!==x*y)throw Error("product mismatch");checks++;}
 function bin(n,k){if(k<0||k>n)return 0n;let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-i+1)/BigInt(i);return z;}
 // Independent row insertion oracle, not the column traversal.
 function oracle(S,L){let row=null,t=S;for(const r of L){t+=r;const next=Array(t+1).fill(0n);let prev=0n;let z=bin(t-1,r-2); // coefficient for k=0; recompute k=1 seed below
 z=bin(t-2,r-2);
 for(let k=1;k<=t;k++){if(row)prev+=row[k-1]||0n;else prev=1n;
 if(r===1){if(k===t)next[k]=prev;}else if(k<=t-r+1){next[k]=prev*z;if(k<t-r+1)z=z*BigInt(t-r-k+1)/BigInt(t-k-1);}}
 row=next;}return row.reduce((a,b)=>a+b,0n);}
 function profile(S,L,check){let t=S,school=0,pairs=0,terms=0,ab=0,peak=0;const T=[],A=L.map(()=>0n),Z=[];for(const r of L){t+=r;T.push(t);Z.push(r===1?1n:bin(t-2,r-2));}let zb=Z.reduce((s,z)=>s+bytes(z),0);
 for(let k=1;k<=t;k++)for(let j=L.length-1;j>=0;j--){const r=L[j],end=T[j],p=j?A[j-1]:1n;if(r===1?(k!==end||!p):k>end-r+1)continue;const z=Z[j];if(p){const a=bytes(p),b=bytes(z),q=p*z,v=A[j]+q;school+=a*b;pairs+=plan(a,b).cost;terms++;peak=Math.max(peak,ab+zb+bytes(q)+bytes(v)+4*L.length);ab+=bytes(v)-bytes(A[j]);A[j]=v;}if(r>1){const next=k<end-r+1?z*BigInt(end-r-k+1)/BigInt(end-k-1):0n;zb+=bytes(next)-bytes(z);Z[j]=next;}}
 const count=A.at(-1);if(check&&count!==oracle(S,L))throw Error("row/column mismatch");return {S,m:L.length,total:t,bits:count.toString(2).length,school,pairs,terms,peak};}
 let rowChecks=0;for(let s=0;s<=5;s++)for(let a=1;a<=5;a++)for(let b=1;b<=5;b++)for(let c=1;c<=5;c++){profile(s,[a,b,c],true);rowChecks++;}
 const cases=[profile(0,Array(47).fill(6),true),profile(2000,Array(30).fill(123),false),profile(0,[...Array(46).fill(123),120],false)];
 if(cases[2].school!==24584889737||cases[2].bits!==31483||cases[2].terms!==131929)throw Error("pinned trace mismatch");
 return {checks,rowChecks,cases,memoEntries:memo.size,scope:"host product differential; full profiles use BigInt, unpadded rectangular upper estimate of leaf byte pairs, not lower bound or cycle/storage proof; peak payload only"};
}
if(require.main===module)console.log('HOST_V32_RECTANGULAR_PROFILE='+JSON.stringify(suite()));
module.exports={suite};
