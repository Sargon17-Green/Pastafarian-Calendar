'use strict';
// PC-BRANCH-LOGO-IDO | Du samtalenta aritmetiki pri N e W. QA izolita.
// "bazo" extraktas la interna kalkulo de qa.fj.walk. "paro" uzas la du
// arrayi de qa.fh.block. "ligo" trairas la reduktita vektori en la nova voyo.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const {setupOracle}=require('./logo_weave_tail_oracle_v1.js');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const {setup}=require('./logo_weave_factor_host_v1.js');
const [mode,dir,kind]=process.argv.slice(2);
assert(/^[a-zA-Z0-9_-]+$/.test(dir));assert(['bazo','paro','ligo'].includes(kind));
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function exact(path,h){
  const val=fs.readFileSync(path,'utf8');assert.equal(sha(val),h);return val;
}
const joined=exact('qa/logo_weave_join_v1.logo','d071397e47319089de4f67edeb06ddf01ddf5024f118c7b00c6e24fa2cbd594d');
exact('qa/logo_weave_frontier_pair_v1.logo','1b1bdb2087c96433ba94e6f36903362b5ee6b9a31af77d75696431fc5e039790');
const at=joined.indexOf('      make "n :cut\n      make "j :o');
const end=joined.indexOf('      ; Nur la sequanta :left strati',at);
assert(at>0&&end>at);
const block=joined.slice(at,end);
const load='load "qa/logo_weave_frontier_pair_v1.logo\n';
function bi(n){
  const a=[];assert(n>=0n);if(!n)return '[0 [0]]';
  while(n){a.push(n%10000n);n/=10000n;}
  return '[1 ['+a.join(' ')+']]';
}
let src='',want='',checked=0,positions=[];
if(kind==='ligo'){
  exact('proof/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
  const d=exact('join/walk.logo','6f85d9343442e43e7a5b20bdab962a72ffe3f646c30e4ac6c8dfbff636d21c8b');
  want=exact('join/walk.log','8dcdb6ef7e11f094e1831410f170743b36cd02446003b0985c9420d662bf0cb4');
  const fresh=`      localmake "chosen qa.fh.block :cut :w :q :decode :target :a :o :c :s
      if emptyp :chosen [output []]
      make "j first :chosen
      make "m item 2 :chosen
      make "cut item 3 :chosen
      make "w item 4 :chosen
      make "n last :chosen
`;
  const adapted=joined.replace(block,fresh);
  assert.equal(adapted.replace(fresh,block),joined);
  src=d.replace('load "qa/logo_weave_join_v1.logo\n',load+adapted+'\n');
  assert(src!==d&&src.includes(fresh));
  checked=2145;
}else{
  exact(dir+'/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
  const data=exact('wf/diagnostic.log','be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
  const v=data.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number),r=v.slice(),f=setup(v),count=setupOracle(v);
  let q=data.match(/^WX_ASK_RANK 1 \[([0-9 ]+)\]$/m)[1].split(' ').reduceRight((n,x)=>10000n*n+BigInt(x),0n);
  const w=f.unrank(q);
  src='load "'+dir+'/bi-optimized.logo\nload "qa/logo_weave_factor_walk_v1.logo\nload "qa/logo_weave_open_tail_v1.logo\n';
  if(kind==='paro')src+=load;
  else src+=`to qa.fh.block :cut :w :q :decode :target :a :o :c :s
  localmake "k count (arraytolist :a)
  local [n j t done m pn pw]
`+block+'  output (list :j :m :cut :w :n)\nend\n';
  let o=0;
  for(let i=0;i<255;i++){
    const j=w[i],{blocks}=f(r,o);
    let skip=0n;
    for(const x of blocks)if(x.j<j)skip+=x.n;
    if(j<o&&positions.length<3&&i>=[40,115,205][positions.length]&&o-j>=[10,25,39][positions.length]){
      const c=r.findIndex(Boolean),open=r.slice(0,o),s=open.reduce((x,y)=>x+y,0);
      const W=countResidual(open,o),after=open.slice();after[j]--;
      const nextW=countResidual(after,o);let n=0n,before=0n,chosen=0n;
      for(let t=c;t<o;t++)if(t===c||r[t]>1){
        const a=r.slice();a[t]--;const z=count(a,o);n+=z;
        if(t<j)before+=z;if(t===j)chosen=z;
      }
      assert.equal(before,skip);assert(q>before&&q<=before+chosen);assert.equal(n*nextW,chosen*W);
      positions.push({pos:i+1,opened:o,visits:o-j});
      src+='make "argn '+bi(n)+'\nmake "argw '+bi(W)+'\nmake "vec listtoarray ['+r.join(' ')+']\n';
      for(const decode of [true,false]){
        const tag='FH_'+(++checked);
        const req=decode?bi(q)+' "true 0':'[1 [1]] "false '+(j+1);
        src+='print (sentence ['+tag+'] (qa.fh.block :argn :argw '+req+' :vec '+o+' '+(c+1)+' '+s+'))\n';
        want+=tag+' '+[j+1,r[j],bi(before),bi(nextW),bi(chosen)].join(' ')+'\n';
      }
    }
    q-=skip;r[j]--;o=Math.max(o,j+1);
  }
  assert.equal(positions.length,3);
  src+='print [FH_FIN]\nbye\n';want+='FH_FIN\n';
}
if(mode==='preti')fs.writeFileSync(dir+'/walk.logo',src,{flag:'wx'});
else{
  assert.equal(mode,'kontrolo');exact(dir+'/walk.logo',sha(src));exact(dir+'/walk.log',sha(want));
  const m=JSON.parse(fs.readFileSync(dir+'/walk.json','utf8'));
  assert(m.code===0&&m.cpu>0&&m.wall>0&&m.wall<=180&&m.rss>0&&m.rss<2097152&&m.va===2147483648);
  console.log(JSON.stringify({kind,checked,positions,metrics:m,driver:sha(src),log:sha(want)}));
  console.log('FH_PASIS');
}
