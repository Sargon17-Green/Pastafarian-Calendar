'use strict';
// PC-BRANCH-LOGO-IDO. Oraklo per sumo glitanta, sen binomiali por la
// kompozuri. La trairo di la teksado ne exekutesas en ca testo.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const mode=process.argv[2];
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const read=p=>fs.readFileSync(p,'utf8');
const c=read('wf/corners.json');
assert.equal(sha(c),'ae89665a12055532367dd2ad758b452fde827d0bf561f42fffdd362fe0bcf716');
const v=JSON.parse(c).v;
const lim=5778,K=47;
const dp=[Array(lim+1).fill(0n)];dp[0][0]=1n;
for(let k=1;k<=K;k++){
  const row=[],q=dp[k-1];let n=0n;
  for(let s=0;s<=lim;s++){
    if(s>=4)n+=q[s-4];if(s>=124)n-=q[s-124];
    row.push(n);
  }
  dp.push(row);
}
function rank(w){
  let s=w.reduce((a,b)=>a+b,0),k=w.length,r=1n;
  for(const x of w){assert(x>=4&&x<=123);k--;for(let j=4;j<x;j++)r+=dp[k][s-j];s-=x;}
  assert.equal(s,0);return r;
}
function bi(n){if(n===0n)return '[0 [0]]';const a=[];while(n){a.push(n%10000n);n/=10000n;}return '[1 ['+a.join(' ')+']]';}
const list=a=>'['+a.join(' ')+']';
let src=['proof/bi-optimized.logo','src/stage02_context.logo','qa/logo_month_geometry_candidate_v2.logo','qa/logo_weave_factor_walk_v1.logo','qa/logo_weave_month_bin_v1.logo'].map(p=>'load "'+p+'\n').join('');
let out='',checks=0,probes=0;
function check(expr,want){
  const tag='FB_'+(++checks);src+='print (sentence ['+tag+'] (list ('+expr+')))\n';out+=tag+' '+want+'\n';
}
function vector(a){
  const s=a.reduce((x,y)=>x+y,0),k=a.length;
  assert(s<=lim);const q=rank(a),n=dp[k][s];assert(q>0n&&q<=n);
  check('qa.ml.count '+s+' '+k,bi(n));
  check('qa.ml.unrank '+s+' '+k+' '+bi(q),list(a));
  check('qa.ml.rank '+s+' '+k+' '+list(a),bi(q));
}
vector(v);
vector([...Array(46).fill(123),120]);vector([120,...Array(46).fill(123)]);
vector([4,123,4,51]);vector([4,4,4,4]);vector([123]);
for(let k=0;k<=46;k++)for(const n of new Set([k-1,k,2*k,5778-k])){
  let b=n<k?0n:1n;for(let i=1;i<=k;i++)b=b*BigInt(n-i+1)/BigInt(i);
  check('qa.ml.choose '+n+' '+k,bi(b));probes++;
}
check('qa.ml.choose 5779 10','[]');
check('qa.ml.choose 5778 47','[]');
src+='print (sentence [FB_STATS] :fz.bin.new :fz.bin.hits :fz.bin.max)\nprint [FB_FIN]\nbye\n';
if(mode==='preti')fs.writeFileSync('fzg/walk.logo',src,{flag:'wx'});
else{
  assert.equal(mode,'kontrolo');assert.equal(read('fzg/walk.logo'),src);
  const log=read('fzg/walk.log'),metrics=JSON.parse(read('fzg/walk.json'));
  assert(metrics.code===0&&metrics.wall>0&&metrics.wall<=180&&metrics.va===2147483648&&metrics.rss>0&&metrics.rss<2097152);
  const m=log.match(/^FB_STATS (\d+) (\d+) (\d+)$/m);assert(m&&+m[1]>0&&+m[2]>0&&+m[3]===lim);
  assert.equal(log,out+m[0]+'\nFB_FIN\n');
  console.log(JSON.stringify({checks,probes,misses:+m[1],hits:+m[2],max:+m[3],driver:sha(src),log:sha(log),metrics}));
  console.log('FB_PASIS');
}
