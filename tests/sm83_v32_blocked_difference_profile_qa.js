// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Fixed padded block profile, host only. Each recursive difference product fits half-width.
// workBytes is a modeled reserved scratch schedule: 4*n outer, 5*h+1 per live depth; excludes metadata/VM/caller and is not a native allocation proof.
// Pairs count padded schoolbook leaves (or direct schoolbook when cheaper), not cycle timing.
"use strict";
function suite(){
 const B=x=>x===0n?0:Math.ceil(x.toString(16).length/2),pow=n=>{let k=1;while(k<n)k*=2;return k},mask=n=>(1n<<BigInt(8*n))-1n;
 function mul(a,b,n,leaf){if(n<=leaf)return a*b;const h=n/2,s=BigInt(8*h),m=mask(h),a0=a&m,a1=a>>s,b0=b&m,b1=b>>s,z0=mul(a0,b0,h,leaf),z2=mul(a1,b1,h,leaf),d=a0-a1,e=b1-b0,z=mul(d<0n?-d:d,e<0n?-e:e,h,leaf),cross=z0+z2+((d<0n)!==(e<0n)?-z:z);return z0+(cross<<s)+(z2<<(2n*s))}
 function blocked(a,b,leaf){if(a<b)[a,b]=[b,a];if(!b)return 0n;const n=pow(B(b)),s=BigInt(n*8),m=mask(n);let q=0n,k=0n;while(a){q+=mul(a&m,b,n,leaf)<<k;a>>=s;k+=s}return q}
 function pairs(a,b,leaf){if(!a||!b)return 0;let n=pow(Math.min(a,b)),k=n,leaves=1;while(k>leaf){k/=2;leaves*=3}return Math.ceil(Math.max(a,b)/n)*leaves*k*k}
 let checks=0;
 for(const leaf of [4,8,16,32])for(const a of [1,2,7,8,9,15,16,17,31,32,33,63,64,65,127,128,129,255,256,257,4012])for(const b of [1,7,16,33,65,129,256]){
 const x=mask(a),y=mask(b)^(1n<<BigInt(8*b-1));for(const [u,v] of [[x,y],[x>>3n,y>>2n],[x,0n]]){if(blocked(u,v,leaf)!==u*v)throw Error("multiplication differential");checks++}}
 function profile(S,L){
 let t=S,ops=0,school=0,terms=0,maxSmall=0,maxLarge=0,peak=0,counts=[4,8,16,32].map(leaf=>({leaf,pairs:0,workBytes:0}));
 const T=[],A=L.map(()=>0n),Z=[];
 for(const r of L){t+=r;T.push(t);let z=1n;for(let i=1;i<=r-2;i++)z=z*BigInt(t-r+i)/BigInt(i);Z.push(z)}
 let ab=0,zb=Z.reduce((s,z)=>s+B(z),0);
 for(let k=1;k<=t;k++)for(let j=L.length-1;j>=0;j--){const r=L[j],end=T[j],p=j?A[j-1]:1n;if(r===1?(k!==end||!p):k>end-r+1)continue;const z=Z[j];if(p){let a=B(p),b=B(z),q=p*z,v=A[j]+q;school+=a*b;terms++;maxSmall=Math.max(maxSmall,Math.min(a,b));maxLarge=Math.max(maxLarge,Math.max(a,b));peak=Math.max(peak,ab+zb+B(q)+B(v)+4*L.length);for(const c of counts){c.pairs+=Math.min(a*b,pairs(a,b,c.leaf));let n=pow(Math.min(a,b));let scratch=4*n;for(let h=n;h>c.leaf;h/=2)scratch+=5*h+1;c.workBytes=Math.max(c.workBytes,scratch)}ab+=B(v)-B(A[j]);A[j]=v}
 if(r>1){let next=k<end-r+1?z*BigInt(end-r-k+1)/BigInt(end-k-1):0n;zb+=B(next)-B(z);Z[j]=next}}
 return {S,m:L.length,total:t,bits:A.at(-1).toString(2).length,school,terms,maxSmall,maxLarge,peak,counts};
 }
 const cases=[profile(0,Array(47).fill(6)),profile(2000,Array(30).fill(123)),profile(0,[...Array(46).fill(123),120])];
 if(cases[2].school!==24584889737||cases[2].bits!==31483||cases[2].terms!==131929)throw Error("pinned prior trace mismatch");
 return {checks,cases,scope:"Host exact blocked-difference Karatsuba product tests; fixed padded leaf schedule profile with schoolbook minimum, not measured SM83 cycles or full live storage; full trace still uses BigInt products"};
}
if(require.main===module)console.log('HOST_V32_BLOCKED_DIFFERENCE_PROFILE='+JSON.stringify(suite()));
module.exports={suite};
