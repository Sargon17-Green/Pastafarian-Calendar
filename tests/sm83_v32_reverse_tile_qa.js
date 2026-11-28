// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host QA: reverse coefficient stream, tiled exact CRT reconstruction.
// No coefficient row or inverse table. Each tile shares one modular sweep.
// S values consecutive, 0 <= S, S+sum(L) <= 5778; L are positive lengths.
// Bound: multinomial ignoring first/last order; CRT product strictly > bound.
// No Native implementation; see metrics for operation counts and raw payload.
function reverseTileSuite(prior){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const sum=a=>a.reduce((s,x)=>s+x,0),bits=x=>x===0n?0:x.toString(2).length;
 const primes=[];for(let p=65521;p>=32768;p-=2){let ok=true;for(let d=3;d*d<=p;d+=2)if(p%d===0){ok=false;break}if(ok)primes.push(p)}
 function inverse(a,p){let b=p,u=1,v=0;while(b){let q=Math.floor(a/b);[a,b]=[b,a-q*b];[u,v]=[v,u-q*v]}assert(a===1,"inverse");return (u%p+p)%p}
 function residue(L,S,width,p){
  const T=sum(L),stats={dp:0,eval:0,updates:0,inversions:0};
  assert(width>=1&&S>=0&&S+width-1+T<=5778&&p>5778,"domain");
  if(!L.length)return {values:Array(width).fill(1),stats};
  const inv=a=>{stats.inversions++;return inverse(a,p)};
  const C=(n,k)=>{if(k<0||k>n)return 0;k=Math.min(k,n-k);let v=1;for(let i=1;i<=k;i++)v=v*(n-k+i)%p*inv(i)%p;return v};
  let t=0;const rows=L.slice().reverse().map(r=>{let s=t;t+=r;return {s,t,r,a:0,z:r===1?0:C(t-2,r-2)}});
  const values=new Uint16Array(width);let w=C(S+T-1,T-1);
  for(let k=1;k<=T;k++){
   let last=0;
   for(let j=rows.length-1;j>=0;j--){const x=rows[j],q=j?rows[j-1].a:1;let v=0;
    if(x.r===1){if(k===x.t)v=q}
    else if(k<=x.s+1){v=q*x.z%p;stats.dp++;if(k<x.s+1){x.z=x.z*(x.s+1-k)%p*inv(x.t-1-k)%p;stats.updates++}}
    x.a=(x.a+v)%p;if(j===rows.length-1)last=v;
   }
   // D_reverse(k) * C(S+T-k,T-k); adjacent S via exact modular ratio.
   if(last){let z=w,d=T-k;for(let i=0;i<width;i++){values[i]=(values[i]+last*z)%p;stats.eval++;if(i+1<width){z=z*(S+i+d+1)%p*inv(S+i+1)%p;stats.updates++}}}
   if(k<T){w=w*(T-k)%p*inv(S+T-k)%p;stats.updates++}
  }
  return {values:Array.from(values),stats};
 }
 function bound(L,S){let n=S,b=1n;for(const r of L){for(let i=1;i<=r;i++)b=b*BigInt(n+i)/BigInt(i);n+=r}return b}
 function tile(L,S,width,upper=bound(L,S+width-1)){
  let M=1n,x=Array(width).fill(0n),used=0,stats={dp:0,eval:0,updates:0,inversions:0};
  while(M<=upper){let p=primes[used++];assert(p,"prime pool");let P=BigInt(p),r=residue(L,S,width,p),mi=inverse(Number(M%P),p);stats.inversions++;
   for(const k of Object.keys(stats))stats[k]+=r.stats[k];
   for(let i=0;i<width;i++){let d=(r.values[i]-Number(x[i]%P)+p)%p;d=d*mi%p;x[i]+=M*BigInt(d)}M*=P;
  }
  assert(x.every(v=>v<=upper),"CRT bound");
  return {x,used,stats,modularPayload:4*L.length+2*width+2,crtPayload:(width+1)*Math.ceil(bits(M)/8),boundBits:bits(upper)};
 }
 let checks=0,tiles=0;
 for(let m=1;m<=4;m++){function gen(L){if(L.length<m){for(let r=1;r<=4;r++)gen([...L,r]);return}
   for(let S=0;S<=4;S++){let a=tile(L,S,3);tiles++;for(let i=0;i<3;i++){assert(a.x[i]===prior.suffix(S+i,L,0,{slots:0,ops:0}),"tile mismatch "+L+"/"+S+"/"+i);checks++}}
 }gen([])}
 let large=[];for(const L of [Array(47).fill(6),[...Array(46).fill(123),120]]){
   const S=0,width=1,T=sum(L),b=bound(L,S),r=residue(L,S,width,primes[0]),ref=prior.suffix(S,L,0,{slots:0,ops:0});assert(r.values[0]===Number(ref%BigInt(primes[0])),"full residue");
   let M=1n,used=0;while(M<=b)M*=BigInt(primes[used++]);
   large.push({L:T,labels:L.length,used,boundBits:bits(b),countBits:bits(ref),onePrime:r.stats,dpProducts:r.stats.dp*used,crtBytes:2*Math.ceil(bits(M)/8)});
 }
 // Exact large tile on the smaller full-label case; deliberately avoid
 // claiming the much costlier L5778 exact CRT run from a single residue.
 const L=Array(47).fill(6),t=Date.now(),a=tile(L,0,3);
 for(let i=0;i<3;i++)assert(a.x[i]===prior.suffix(i,L,0,{slots:0,ops:0}),"large tile");
 return {tiles,checks,large,exactL282:{used:a.used,stats:a.stats,crtPayload:a.crtPayload,modularPayload:a.modularPayload,ms:Date.now()-t}};
}
if(typeof require!=="undefined"&&require.main===module){
 const fs=require("fs"),path=require("path");
 const src=fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"),"utf8");
 const prior=new Function(src+"\nreturn optimizedSuite(true);")();
 console.log("HOST_V32_REVERSE_TILE="+JSON.stringify(reverseTileSuite(prior)));
}
