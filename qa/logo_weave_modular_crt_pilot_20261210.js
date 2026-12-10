// PC-BRANCH-LOGO-IDO. Modelo QA; ne kodo di produktado.
// Nombro modulara per retrograda transformo; rekonstruktado CRT exakta.
// Uzes nur primi p < 2^26: omna produkto di du residui < 2^52.
"use strict";
const V=[115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,40,25,77,98,122,105];
function mul(a,b,p){return a*b%p;}
function invTable(p,n){
 const a=new Float64Array(n+1); a[1]=1;
 for(let i=2;i<=n;i++)a[i]=p-mul(Math.floor(p/i),a[p%i],p);
 return a;
}
function layer(a,r,d,p,inv){
 const t=a.length-1, b=new Float64Array(r+t);
 let s=0;
 const tails=new Float64Array(t+1);
 for(let q=t;q>=1;q--){s=(s+a[q])%p;tails[q]=s;}
 if(d===2&&r===1){b[1]=s;return b;}
 let c=1;
 for(let q=1;q<=t;q++){
  b[r+q-1]=mul(c,tails[q],p);
  if(q<t)c=mul(mul(c,r+q-d,p),inv[q],p);
 }
 return b;
}
function sum(a,p){let s=0;for(const x of a)s=(s+x)%p;return s;}
function count(v,o,p){
 const inv=invTable(p,v.reduce((a,b)=>a+b,0));
 let a=new Float64Array(v.at(-1)+1);a[v.at(-1)]=1;
 for(let i=v.length-2;i>=0;i--)a=layer(a,v[i],i<o?1:2,p,inv);
 return sum(a,p);
}
// La du ankro-nombri havas identa dextra suffixo; ne rekalkulez ol.
function pair(p){
 const inv=invTable(p,4244);
 let a=new Float64Array(V.at(-1)+1);a[V.at(-1)]=1;
 for(let i=V.length-2;i>=1;i--)a=layer(a,V[i],2,p,inv);
 return [sum(layer(a,V[0],2,p,inv),p),sum(layer(a,V[0]-2,1,p,inv),p)];
}
function prime(p){if(p<2||p%2===0)return p===2;for(let d=3;d*d<=p;d+=2)if(p%d===0)return false;return true;}
function pow(a,n,p){let r=1;while(n){if(n%2)r=mul(r,a,p);a=mul(a,a,p);n=Math.floor(n/2);}return r;}
function fact(n){let f=1n;for(let j=2;j<=n;j++)f*=BigInt(j);return f;}
function upper(v){return fact(v.reduce((a,b)=>a+b,0))/v.reduce((a,b)=>a*fact(b),1n);}
// Oraklo literala: enumerar la legal sequanta etiketo, sen transformo.
function literal(rem,o){
 if(!rem.some(x=>x))return 1n;
 const c=rem.findIndex(x=>x>0);let n=0n;
 for(let j=0;j<rem.length;j++)if(rem[j]>0&&j<=o&&(rem[j]>1||j===c)){
  const a=rem.slice();a[j]--;n+=literal(a,Math.max(o,j+1));
 }
 return n;
}
function testSmall(){
 let cases=0;
 function visit(v,k){if(k===0){
  for(let o=0;o<=v.length;o++){
   const want=literal(v,o);
   for(const p of [65521,67108859])if(count(v,o,p)!==Number(want%BigInt(p)))throw Error("Diferenco mikra "+v+" "+o);
   cases++;
  }return;
 }for(let r=1;r<=3;r++)visit(v.concat(r),k-1);}
 for(let k=1;k<=4;k++)visit([],k);return cases;
}
function exactPair(){
 let a=Array(V.at(-1)+1).fill(0n);a[V.at(-1)]=1n;
 let products=0, limb4=0,limb6=0;
 function step(a,r,d,profile){
  const t=a.length-1,b=Array(r+t).fill(0n);
  let c=1n;
  for(let q=1;q<t;q++)c=c*BigInt(r+q-d)/BigInt(q);
  let s=0n;
  for(let q=t;q>=1;q--){
   s+=a[q];b[r+q-1]=c*s;
   if(profile&&s){
    const x=s.toString(16).length*4,y=c.toString(16).length*4;
    products++;limb4+=Math.ceil(x/13)*Math.ceil(y/13);
    limb6+=Math.ceil(x/19)*Math.ceil(y/19);
   }
   if(q>1)c=c*BigInt(q-1)/BigInt(r+q-d-1);
  }return b;
 }
 for(let i=V.length-2;i>=1;i--)a=step(a,V[i],2,true);
 const total=step(a,V[0],2,true).reduce((a,b)=>a+b,0n);
 const q=step(a,V[0]-2,1,false).reduce((a,b)=>a+b,0n);
 return {total,q,products,limb4,limb6};
}
function run(full=true){
 const small=testSmall(), e=exactPair(), bound=upper(V);
 let m=1n,x=0n,y=0n,k=0;const probes=[],primeList=[];let partial4=null;
 for(let p=67108863;p>33554432&&m<=bound;p-=2){
  if(!prime(p))continue;
  const [a,b]=pair(p),P=BigInt(p);
  if(a!==Number(e.total%P)||b!==Number(e.q%P))throw Error("Diferenco modulara "+p);
  const iv=pow(Number(m%P),p-2,p);
  const u=mul((a-Number(x%P)+p)%p,iv,p),v=mul((b-Number(y%P)+p)%p,iv,p);
  x+=m*BigInt(u);y+=m*BigInt(v);m*=P;k++;primeList.push(p);
  if(probes.length<4)probes.push([p,a,b]);
  if(k===4)partial4={modulusDecimal:m.toString(),totalDecimal:x.toString(),qDecimal:y.toString()};
  if(!full&&k===4)break;
 }
 if(full&&(m<=bound||x!==e.total||y!==e.q))throw Error("Diferenco CRT");
 return {small,products:e.products,limb4Upper:e.limb4,limb6Upper:e.limb6,totalDigits:e.total.toString().length,qDigits:e.q.toString().length,boundDigits:bound.toString().length,primes:k,probes,primeList,partial4,totalDecimal:e.total.toString(),qDecimal:e.q.toString(),boundDecimal:bound.toString(),modulusDecimal:m.toString(),crt:full?"PASIS":"NE_EXEKUTITA"};
}
if(typeof module!=="undefined")module.exports={run,pair,count,exactPair};
if(typeof require!=="undefined"&&require.main===module)console.log(JSON.stringify(run()));
