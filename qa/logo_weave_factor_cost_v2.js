'use strict';
// PC-BRANCH-LOGO-IDO | Kontar la operaci di qa.fp.walk por vera rango.
// Nula tempo-estimo. Ne inkluzas la kosto di generaco di gs, la
// konstruo di binomiali, la kontroli, la adici o la sustrahi.
const assert=require('node:assert/strict');
const fs=require('node:fs'), crypto=require('node:crypto');
const {setup}=require('./logo_weave_factor_host_v1.js');
const dir=process.argv[2];
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const data=fs.readFileSync(dir+'/corners.json','utf8');
const log=fs.readFileSync(dir+'/diagnostic.log','utf8');
assert.equal(sha(data),'ae89665a12055532367dd2ad758b452fde827d0bf561f42fffdd362fe0bcf716');
assert.equal(sha(log),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
const {v,G}=JSON.parse(data), f=setup(v);
const q=log.match(/^WX_ASK_RANK 1 \[([0-9 ]+)\]$/m)[1].split(' ').reduceRight((s,x)=>10000n*s+BigInt(x),0n);
const word=f.unrank(q);
assert.equal(f.rank(word),q);
function coeff(s,m){
  assert(m>=2);
  let a=1n;
  for(let j=1;j<=m-2;j++)a=a*BigInt(s+j)/BigInt(j);
  return a;
}
const digs=x=>Math.ceil(x.toString().length/4);
function simulate(limit) {
  const g=G.map(BigInt),r=v.slice();
  let total=g[0], W=1n, R=0, o=0, c=0, residual=q, next=0n;
  const stats={limit,openingTerms:0,lowerTerms:0,productTerms:0,ratioInputDigits:0,ratios:0,lowerCount:0};
  function mul(a,b,key){
    const n=digs(a)*digs(b);
    stats[key]+=n;
    stats.productTerms+=n;
    return a*b;
  }
  function ratio(a,x,y){
    if(x===y)return a;
    stats.ratios++;stats.ratioInputDigits+=digs(a);
    const num=a*BigInt(x);
    assert.equal(num%BigInt(y),0n);
    return num/BigInt(y);
  }
  for(let i=0;i<limit;i++){
    const j=word[i],left=limit-i-1;
    let fresh=0n,newW=W;
    if(o<v.length){
      if(R===0)fresh=total;
      else {
        newW=mul(W,coeff(R,v[o]),'openingTerms');
        fresh=mul(newW,g[o+1],'openingTerms');
      }
    }
    let cut=total-fresh;
    if(j===o){
      assert(residual>cut);
      W=newW;total=fresh;
      R+=v[o++]-1;
    } else {
      let t=R;total=cut;
      for(let h=o-1;h>=j;h--){
        const prev=h===c?0n:ratio(total,t-r[h],t-1);
        const pw=h===c?0n:o===v.length?prev:ratio(W,t-r[h],t-1);
        if(h===j){cut=prev;W-=pw;total-=prev;}
        else{total=prev;W=pw;}
        t-=r[h];
      }
      if(left>0){
        let s=R;
        for(let k=o;k<Math.min(v.length,o+left+1);k++){
          g[k]-=mul(coeff(s,v[k]),g[k+1],'lowerTerms');
          stats.lowerCount++;
          s+=v[k]-1;
        }
      }
      R--;
    }
    if(--r[j]===0)c++;
    residual-=cut;
    assert(residual>0n&&residual<=total);
    if(left>0)assert.equal(total,W*g[o]);
  }
  if(limit===word.length)assert(total===1n&&residual===1n);
  return {...stats,residual:sha(String(residual)),size:sha(String(total))};
}
for(const lim of [9,255,word.length])console.log(JSON.stringify(simulate(lim)));
