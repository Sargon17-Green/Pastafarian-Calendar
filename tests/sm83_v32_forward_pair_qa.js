// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host QA only; forward two-diagonal fractional fusion, exact quotient, final GCD audit.
'use strict';
function forwardSuite(api,oracle,actual,hashWord){
 const check=(x,msg)=>{if(!x)throw Error(msg||"assert")};
 const sum=a=>a.reduce((s,n)=>s+n,0),abs=n=>n<0n?-n:n,bytes=n=>n===0n?0:Math.ceil(abs(n).toString(16).length/2);
 const gcd=(a,b)=>{a=abs(a);b=abs(b);while(b)[a,b]=[b,a%b];return a};
 function seed(S,L){
  check(Number.isInteger(S)&&S>=0&&L.length<=47&&L.every(r=>Number.isInteger(r)&&r>=2&&r<=123)&&S+sum(L)<=5778);
  const m=L.length,v=L.map(r=>r-1),y=[S],B=Array(m).fill(0n);for(const r of v)y.push(y.at(-1)+r);
  let live=0,peak=0,peakTemp=0,pairs=0,singles=0,div=0,mul=0,width=0,maxDen=0,maxCoeff=0,gcdCalls=0;
  const active=d=>{let i=m-1;while(i>0&&y[i-1]>=d)--i;return i},base=(d,i)=>y[i]-d||v[i];
  function combine(terms){
   let D=1n;const reduced=[];
   for(let [z,n,k] of terms){if(!z||!n)continue;n=BigInt(n);k=BigInt(k);const g=gcd(n,k);++gcdCalls;n/=g;k/=g;D=D/gcd(D,k)*k;++gcdCalls;reduced.push([z,n,k]);}
   let num=0n;for(const [z,n,k] of reduced){const c=n*(D/k);if(c!==1n){++mul;width+=bytes(c)*bytes(z)}maxCoeff=Math.max(maxCoeff,bytes(c));const p=z*c,next=num+p;peakTemp=Math.max(peakTemp,live+bytes(D)+bytes(c)+bytes(num)+bytes(p)+bytes(next));num=next;}
   check(num>=0n&&num%D===0n,"nonintegral fusion");if(D!==1n){++div;width+=bytes(D)*bytes(num)}maxDen=Math.max(maxDen,bytes(D));const q=num/D;peakTemp=Math.max(peakTemp,live+bytes(D)+bytes(num)+bytes(q));return q;
  }
  function put(j,z){live+=bytes(z)-bytes(B[j]);B[j]=z;peak=Math.max(peak,live)}
  for(let d=m?y[m-1]:-1;d>=0;){
   const a=active(d),b=base(d,a);
   if(d+1<=y[m-1]&&d>=1&&active(d-1)===a&&y[a]-d>0){
    const d2=d-1,b2=base(d2,a);
    for(let j=m-1;j>=a;--j){
     const x=y[j]-d2,w=v[j];++pairs;
     if(j===m-1)put(j,combine([[B[j],(x+w-1)*(x+w),b*b2]]));
     else{
      const terms=[[B[j],(x-1)*x,b*b2],[B[j+1],w,x+w]];
      if(j+1===m-1)terms.push([B[j+1],x*w,(x+w-1)*(x+w+v[j+1])]);
      else{terms.push([B[j+1],x*w,(x+w-1)*(x+w)]);terms.push([B[j+2],-x*w*v[j+1],(x+w-1)*(x+w)*(x+w+v[j+1])]);}
      put(j,combine(terms));
     }
    }d-=2;
   }else{for(let j=m-1;j>=a;--j){const x=y[j]-d,w=v[j];++singles;if(j===m-1)put(j,x===0?1n:combine([[B[j],x+w,b]]));else put(j,combine([[B[j],x,b],[B[j+1],w,x+w]]));}--d;}
  }
  let g=0n;for(const z of B)g=gcd(g,z);
  return {B,v,y,N:B[0]??1n,metrics:{pairs,singles,div,mul,width,maxDen,maxCoeff,gcdCalls,peak,peakTemp,finalRaw:live,finalGcdBytes:bytes(g),finalCompressed:bytes(g)+B.reduce((n,z)=>n+bytes(z/g),0)}};
 }
 const primes=[];for(let n=2;n<=5778;n++)if(primes.every(p=>p*p>n||n%p!==0))primes.push(n);
 function factorAudit(B){
  let raw=0,encoded=0,chosen=0,probes=0,divisions=0,factors=0,factoredEntries=0,maxResidual=0;
  for(const z of B){
   check(z>=0n);const rb=bytes(z);raw+=rb;
   if(!z){encoded+=4;chosen+=3;continue;}
   let r=z,rebuild=1n,nf=0;
   for(const p of primes){const k=BigInt(p);let e=0;while(r!==1n){++probes;if(r%k)break;r/=k;++e;++divisions;}if(e){check(e<=65535);rebuild*=k**BigInt(e);++nf;}if(r===1n)break;}
   check(rebuild*r===z,"E_FACTOR_RECONSTRUCT");
   const fb=5+bytes(r)+4*nf,rawBytes=3+rb;encoded+=fb;chosen+=Math.min(fb,rawBytes);factors+=nf;if(fb<rawBytes)++factoredEntries;maxResidual=Math.max(maxResidual,bytes(r));
  }
  return {raw,encoded,chosen,probes,divisions,factors,factoredEntries,maxResidual,limit:98134,fitFinalOnly:chosen<=98134};
 }
 const records=[];let checks=0;
 function test(S,L,expected,rank,tag,pinnedWord){
  const t=seed(S,L),r=api.seed(S,L);check(t.N===r.N&&t.B.every((z,j)=>z===r.B[j]),"frontier mismatch "+S+" "+L);
  check(t.N===oracle.suffix(S,L,0,{slots:0,ops:0}),"row count mismatch");
  if(expected!==undefined)check(t.N===BigInt(expected),"actual count");
  let word;if(rank!==undefined){word=api.unrank(L,BigInt(rank),t).word;check(word.join()===api.unrank(L,BigInt(rank),r).word.join(),"word mismatch");}
  let pinnedWordSha256,forwardWordSha256;
  if(pinnedWord!==undefined){check(Array.isArray(pinnedWord)&&Array.isArray(word),"E_PINNED");check(word.length===pinnedWord.length&&word.every((v,i)=>v===pinnedWord[i]),"E_PINNED_WORD");if(hashWord){pinnedWordSha256=hashWord(pinnedWord);forwardWordSha256=hashWord(word);check(pinnedWordSha256===forwardWordSha256,"E_PINNED_HASH");}}
  ++checks;if(tag)records.push({tag,S,L:S+sum(L),baselineRatios:r.ratios,baselineBytes:r.stateBytes,...t.metrics,wordLength:word?.length,pinnedWordSha256,forwardWordSha256,factorAudit:factorAudit(t.B)});
 }
 function rec(L){for(let S=0;S<=4;S++)test(S,L);if(L.length<3)for(let n=2;n<=5;n++)rec([...L,n])}
 rec([]);test(0,Array(47).fill(6),undefined,1n,"L282 rank1");test(2000,Array(30).fill(123),undefined,undefined,"S2000 L5690");test(0,[...Array(46).fill(123),120],undefined,1n,"L5778 rank1 late");
 for(let i=0;i<actual.length;i++){const r=actual[i];check(Array.isArray(r.pinnedWord),"E_PINNED");test(0,r.lengths,r.count,r.rank,"actual "+(i+1),r.pinnedWord)}
 return {checks,records,scope:"Host exact forward frontier. Width products and selected temporary payload only, not whole memory/T; common gcd measured at final seed only."};
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');const raw=fs.readFileSync(path.join(__dirname,'sm83_v32_shared_prefix_qa.js'));assert.equal(crypto.createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),'25ba632e849c71428dcb068b6176a0289bab2e7b');const oracle=new Function(raw.toString()+'\nreturn optimizedSuite(true);')();const data=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));assert.equal(data.schema,'sm83-v32-byte-bank-input-v1');assert.equal(data.pinnedOracleBlob,'25ba632e849c71428dcb068b6176a0289bab2e7b');assert.equal(data.actualPaths.length,6);const report=forwardSuite(require('./sm83_v32_diagonal_qa.js'),oracle,data.actualPaths,word=>crypto.createHash('sha256').update(Buffer.from(word)).digest('hex'));assert.equal(report.checks,434);assert.equal(report.records.filter(r=>r.pinnedWordSha256&&r.pinnedWordSha256===r.forwardWordSha256).length,6);console.log('HOST_V32_FORWARD_PAIR=PASS '+JSON.stringify(report));}
module.exports={forwardSuite};
