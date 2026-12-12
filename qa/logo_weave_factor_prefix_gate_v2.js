'use strict';
// PC-BRANCH-LOGO-IDO | QA di la intervalo di un prefixo. Nula vorto en la eniro.
// La modo "reala" postulas la kontrolita artifakto dil serio, inkluzive la manifesto.
// node qa/logo_weave_factor_prefix_gate_v2.js preti|kontrolo reduktita|reala DIR LONGESO [CRT_DIR] [v3]
const fs = require('node:fs'), crypto = require('node:crypto'), assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {countResidual} = require('./logo_weave_residual_rolling_count_v1.js');
const [mode,kind,dir,amount,crt,variant]=process.argv.slice(2);
assert(variant===undefined||variant==='v3');
const pack=variant==='v3';
const read=s=>fs.readFileSync(s,'utf8');
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const list=a=>'['+a.join(' ')+']';
const lim=Number(amount);
assert(/^[a-zA-Z0-9._/-]+$/.test(dir));
assert(Number.isSafeInteger(lim)&&lim>0);
function bi(n){
  assert(n>0n);
  const x=[];
  while(n){x.push(n%10000n);n/=10000n;}
  return '[1 '+list(x)+']';
}
const base=dir+'/walk';
assert.equal(sha(read(dir+'/bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
let v,q,gs;
if(kind==='reala'){
  assert(crt && crt!==dir);
  execFileSync('sha256sum',['-c','manifest.sha256'],{cwd:crt,stdio:'pipe'});
  assert.equal(read(crt+'/source-sha.txt').trim(),'d28103950be0809f86792ac334214163a9163563');
  assert.equal(read(crt+'/ucblogo-sha.txt').trim(),'a0215433f07384e4c42fe247525867f11e6f32f7');
  assert.equal(read(crt+'/native-exit.txt').trim(),'0');
  assert(read(crt+'/reala-check.log').split('\n').includes('WF_REAL_PASIS'));
  const diag=read(crt+'/diagnostic.log');
  assert.equal(sha(diag),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
  v=diag.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number);
  function convert(s){
    return s.split(' ').reduceRight((a,x)=>a*10000n+BigInt(x),0n);
  }
  q=convert(diag.match(/^WX_ASK_RANK 1 \[([0-9 ]+)\]$/m)[1]);
  assert.equal(sha(read(crt+'/corners.json')),'ae89665a12055532367dd2ad758b452fde827d0bf561f42fffdd362fe0bcf716');
  const obj=JSON.parse(read(crt+'/corners.json'));
  assert.deepEqual(obj.v,v);
  gs=obj.G.map(BigInt);
  assert.equal(gs.length,v.length+1);
  assert.equal(gs[0],convert(diag.match(/^WX_ASK_TOTAL 1 \[([0-9 ]+)\]$/m)[1]));
  assert.equal(gs.at(-1),1n);
  // La interna manifesto ne suficas. La vokanto devas verifikar la ZIP de GitHub.
  // Rekalkulez anke la 46 G per la ne-faktorigita oraklo ante la generaco.
  if(mode==='preti'){
    const r=v.slice();
    let w=1n,s=0;
    for(let i=0;i<gs.length;i++){
      assert.equal(w*gs[i],countResidual(r,i));
      if(i<v.length){
        const m=--r[i];
        for(let k=1;k<m;k++)w=w*BigInt(s+k)/BigInt(k);
        s+=m;
      }
    }
  }
} else {
  assert.equal(kind,'reduktita');
  v=[6,4,5,7,6,5,8,7,5,6,8,4];
  q=countResidual(v,0)*7n/13n;
}
assert(lim<=v.reduce((a,b)=>a+b,0));
let src='load "'+dir+'/bi-optimized.logo\nload "qa/logo_weave_factor_walk_v1.logo\nload "qa/logo_weave_factor_prefix_v2.logo\n';
src+='make "v '+list(v)+'\nmake "q '+bi(q)+'\nmake "lim '+lim+'\n';
if(gs){
  src+='make "gs []\n';
  for(const g of gs.slice().reverse())src+='make "gs fput '+bi(g)+' :gs\n';
} else src+='make "gs qa.fw.start :v\n';
src+=`print [FP_KOMENCO]
make "out qa.fp.walk :v :gs :q "true :lim
print (sentence [FP_V] (first :out))
print (sentence [FP_Q] (item 2 :out))
print (sentence [FP_N] (last :out))
make "back qa.fp.walk :v :gs (first :out) "false :lim
print (sentence [FP_RETRO] (first :back))
print (sentence [FP_LO] (item 2 :back))
print (sentence [FP_GRANDESO] (last :back))
print [FP_FIN]
bye
`;
if(pack){
  // Uzez nur la privata multipliko por la tri voki. La originali restas lekt-ebla.
  const walk=read('qa/logo_weave_factor_walk_v1.logo');
  const prefix=read('qa/logo_weave_factor_prefix_v2.logo');
  assert.equal(sha(walk),'fda1192548736b35cc7287a98b3d8521783e292accd442cdeb87d1885612f16a');
  assert.equal(sha(prefix),'704e9c8b877bef68e4f6e9bb852e29c6c7e95053833d384313dbde4fcd31bf05');
  assert.equal(sha(read('qa/logo_weave_factor_pack_v3.logo')),'f4f073a98d201286dc46c72e409093d8a4d86ac9a9679652d7cb19a71335e4fd');
  const original=walk.slice(walk.indexOf('to qa.fw.lower '),walk.indexOf('to qa.fw.walk '))+prefix;
  assert.equal(original.split('bi.mul ').length,4);
  const altered=original.replaceAll('bi.mul ','qa.fx.mul ').replaceAll('qa.fw.lower ','qa.fx.lower ').replaceAll('qa.fp.walk ','qa.fx.walk ');
  assert.equal(altered.replaceAll('qa.fx.mul ','bi.mul ').replaceAll('qa.fx.lower ','qa.fw.lower ').replaceAll('qa.fx.walk ','qa.fp.walk '),original);
  const end='    setitem :j :a (:m - 1)';
  assert.equal(altered.split(end).length,2);
  const trace='    if (remainder (:lim - :left) 16) = 0 [print (sentence [FP_PASO] :decode (:lim - :left))]';
  src=src.replace('load "qa/logo_weave_factor_prefix_v2.logo','load "qa/logo_weave_factor_pack_v3.logo\n'+altered.replace(end,end+'\n'+trace))
    .replaceAll('qa.fp.walk ','qa.fx.walk ');
}
if(mode==='preti')fs.writeFileSync(base+'.logo',src);
else {
  assert.equal(mode,'kontrolo');
  assert.equal(sha(read(base+'.logo')),sha(src));
  const metrics=JSON.parse(read(base+'.json'));
  assert(metrics.code===0&&metrics.wall>0&&metrics.wall<=(pack?2400:kind==='reala'?600:180)&&metrics.cpu>0&&metrics.rss>0&&metrics.rss<2097152&&metrics.va===2147483648);
  let o=0,r=v.slice(),N=countResidual(r,0),left=q,lo=1n,blocks=0;
  const word=[];
  const count=pack?require('./logo_weave_tail_oracle_v1.js').setupOracle(v):countResidual;
  for(let i=0;i<lim;i++){
    const c=r.findIndex(Boolean);
    let n=0n,found=-1,b=0n;
    for(let j=c;j<=o&&j<r.length;j++){
      if(!r[j]||(r[j]===1&&c!==j))continue;
      const a=r.slice();a[j]--;
      const x=count(a,Math.max(o,j+1));
      n+=x;blocks++;
      if(found<0){
        if(left<=x){found=j;b=x;}
        else{left-=x;lo+=x;}
      }
    }
    assert.equal(n,N);assert(found>=0&&left>0n&&left<=b);
    word.push(found+1);r[found]--;o=Math.max(o,found+1);N=b;
  }
  assert.equal(q,lo+left-1n);
  if(pack){
    assert.equal(countResidual(r,o),N);
    if(kind==='reala'&&lim===255)assert.equal(o,45);
  }
  const steps=flag=>pack?Array.from({length:Math.floor(lim/16)},(_,i)=>'FP_PASO '+flag+' '+((i+1)*16)):[];
  const want=['FP_KOMENCO',...steps('true'),'FP_V '+word.join(' '),'FP_Q '+bi(left).slice(1,-1),
    'FP_N '+bi(N).slice(1,-1),...steps('false'),'FP_RETRO '+word.join(' '),'FP_LO '+bi(lo).slice(1,-1),
    'FP_GRANDESO '+bi(N).slice(1,-1),'FP_FIN',''].join('\n');
  const log=read(base+'.log');
  assert.equal(sha(log),sha(want));
  console.log(JSON.stringify({kind,lim,blocks,opened:o,word,rank:sha(String(q)),residual:sha(String(left)),
    lower:sha(String(lo)),size:sha(String(N)),driver:sha(src),raw:sha(log),metrics}));
  console.log('FP_INTERVALO_PASIS');
}
