'use strict';
// PC-BRANCH-LOGO-IDO | Nova aritmetiko por nur la inversa direcino.
// La prefixo venas de FP_V en la artifakto dil nefinita exekuto.
// La eniro di Logo ne kontenas la komenca rango o la atendita intervalo.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const {setupOracle}=require('./logo_weave_tail_oracle_v1.js');
const {valid}=require('./logo_weave_lexicographic_rank_v1.js');
const {setup}=require('./logo_weave_factor_host_v1.js');
const [mode,dir]=process.argv.slice(2);
assert(/^[a-zA-Z0-9_-]+$/.test(dir));
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function exact(path,h){
  const val=fs.readFileSync(path,'utf8');assert.equal(sha(val),h);return val;
}
for(const cwd of ['wf','fp'])execFileSync('sha256sum',['-c','manifest.sha256'],{cwd,stdio:'pipe'});
const diag=exact('wf/diagnostic.log','be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
const corners=JSON.parse(exact('wf/corners.json','ae89665a12055532367dd2ad758b452fde827d0bf561f42fffdd362fe0bcf716'));
const front=exact('fp/walk.log','9f2d481e88e04d74faa94e4fb16b21645546b6366401f851c9d674124334acc2');
const suffix=exact('tailfull/walk.log','e2689b8e79e80b2db0880d2318ec8ed367eb85d616a21111a1fcc487276ff022');
const link=JSON.parse(exact('qa/evidence/weave-portions-20261212/link.log','742c73edfb17cefa74bad66930544584d4b62c5c9a573b4d1fe1deac698943c2').split('\n')[0]);
assert(link.prefixForward&&link.tail.complete&&!link.bothDirections&&link.wrapper.exit===124);
const joined=exact('qa/logo_weave_join_v1.logo','d071397e47319089de4f67edeb06ddf01ddf5024f118c7b00c6e24fa2cbd594d');
exact('qa/logo_weave_frontier_pair_v1.logo','1b1bdb2087c96433ba94e6f36903362b5ee6b9a31af77d75696431fc5e039790');
exact(dir+'/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
const a=joined.indexOf('      make "n :cut\n      make "j :o'),b=joined.indexOf('      ; Nur la sequanta :left strati',a);
assert(a>0&&b>a);
const block=joined.slice(a,b);
const fresh=`      localmake "chosen qa.fh.block :cut :w :q :decode :target :a :o :c :s
      if emptyp :chosen [output []]
      make "j first :chosen
      make "m item 2 :chosen
      make "cut item 3 :chosen
      make "w item 4 :chosen
      make "n last :chosen
`;
const trace='    if (remainder (:lim - :left) 16) = 0 [print (sentence [FI_PASO] (:lim - :left))]\n';
const place='    setitem :j :a (:m - 1)';
assert.equal(joined.split(place).length,2);
const adapted=joined.replace(block,fresh).replace(place,trace+place);
assert.equal(adapted.replace(trace,'').replace(fresh,block),joined);
const list=a=>'['+a.join(' ')+']';
function digits(x){
  assert(x>0n);const a=[];
  while(x){a.push(x%10000n);x/=10000n;}
  return '1 '+list(a);
}
const parse=s=>s.split(' ').reduceRight((n,x)=>n*10000n+BigInt(x),0n);
const v=diag.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number);
const p=front.match(/^FP_V ([0-9 ]+)$/m)[1].split(' ').map(Number);
const w=suffix.match(/^FT_2 \[\[([0-9 ]+)\] \[1 \[([0-9 ]+)\]\] \[1 \[1\]\]\]$/m);
const q=parse(w[2]),tail=w[1].split(' ').map(Number);
const all=p.concat(tail).map(x=>x-1),G=corners.G.map(BigInt);
assert.equal(p.length,255);assert.equal(tail.length,3989);assert.equal(sha(all.join(',')),link.word);
assert(valid(v,all));assert.deepEqual(v,corners.v);assert.equal(G.length,46);assert.equal(G[45],1n);
assert.equal(sha(String(q)),link.residual);assert.equal(parse(front.match(/^FP_Q 1 \[([0-9 ]+)\]$/m)[1]),q);
let src='load "'+dir+'/bi-optimized.logo\n';
for(const key of ['factor_walk_v1','factor_pack_v3','open_tail_v1','frontier_pair_v1'])src+='load "qa/logo_weave_'+key+'.logo\n';
src+=adapted+'\nmake "v '+list(v)+'\nmake "gs []\n';
for(const g of G.slice().reverse())src+='make "gs fput ['+digits(g)+'] :gs\n';
src+='make "p '+list(p)+'\n';
src+=`print [FI_KOMENCO]
make "back qa.fj.walk :v :gs :p "false (count :p)
print (sentence [FI_V] (first :back))
print (sentence [FI_LO] (item 2 :back))
print (sentence [FI_N] (last :back))
print [FI_FIN]
bye
`;
if(mode==='preti'){
  fs.writeFileSync(dir+'/walk.logo',src,{flag:'wx'});
}else{
  assert.equal(mode,'kontrolo');
  exact(dir+'/walk.logo',sha(src));
  const m=JSON.parse(fs.readFileSync(dir+'/walk.json','utf8'));
  assert(m.code===0&&m.cpu>0&&m.wall>0&&m.wall<=2400&&m.rss>0&&m.rss<2097152&&m.va===2147483648);
  const r=v.slice(),count=setupOracle(v);
  let n=G[0],o=0,lo=1n,blocks=0;
  assert.equal(n,countResidual(v,0));
  for(const target of p){
    const c=r.findIndex(Boolean);let sum=0n,chosen=0n;
    for(let j=c;j<=o&&j<r.length;j++)if(j===c||r[j]>1){
      const rest=r.slice();rest[j]--;
      const x=count(rest,Math.max(o,j+1));
      sum+=x;blocks++;if(j+1<target)lo+=x;if(j+1===target)chosen=x;
    }
    assert.equal(n,sum);assert(chosen>0n);n=chosen;
    r[target-1]--;o=Math.max(o,target);
  }
  assert.equal(o,45);assert.equal(blocks,9521);assert.equal(n,countResidual(r,o));
  const start=parse(diag.match(/^WX_ASK_RANK 1 \[([0-9 ]+)\]$/m)[1]);
  assert.equal(lo+q-1n,start);assert.equal(setup(v).rank(all),start);
  assert.equal(sha(String(n)),link.size);assert.equal(sha(String(lo)),link.lower);
  const steps=Array.from({length:15},(_,i)=>'FI_PASO '+(16*(i+1)));
  const want=['FI_KOMENCO',...steps,'FI_V '+p.join(' '),'FI_LO '+digits(lo),'FI_N '+digits(n),'FI_FIN',''].join('\n');
  const raw=exact(dir+'/walk.log',sha(want));
  console.log(JSON.stringify({blocks,opened:o,positions:p.length,rank:sha(String(start)),word:link.word,lower:link.lower,residual:link.residual,size:link.size,metrics:m,driver:sha(src),raw:sha(raw)}));
  console.log('FI_INVERSA_PASIS');
}
