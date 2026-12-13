'use strict';
// PC-BRANCH-LOGO-IDO. Testo di la kunligo. Nula afirmo pri la plena ASK.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const {literal,valid}=require('./logo_weave_lexicographic_rank_v1.js');
const [mode,dir]=process.argv.slice(2);
assert(['fza','fzb'].includes(dir));assert(['preti','kontrolo'].includes(mode));
const read=p=>fs.readFileSync(p,'utf8');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
function exact(p,h){const s=read(p);assert.equal(hash(s),h,p);return s;}
function locked(p,h){const s=read(p);assert.equal(crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex'),h,p);return s;}
const list=a=>'['+a.join(' ')+']';
function bi(x){assert(x>0n);const a=[];while(x){a.push(x%10000n);x/=10000n;}return '[1 '+list(a)+']';}
const crt=exact('crt-cache.logo','92c267f9d27225494dae8939e9477b4e736a9bcc0866f14bdfe5f188c3bf7c4a');
const c=JSON.parse(exact('wf/corners.json','ae89665a12055532367dd2ad758b452fde827d0bf561f42fffdd362fe0bcf716'));
assert.equal(c.G.length,46);assert.equal(c.v.length,45);assert.equal(c.G.at(-1),'1');
assert(crt.split('\n').includes('make "WX.CRT.V '+list(c.v)));
assert(crt.split('\n').includes('make "WX.CRT.N '+bi(BigInt(c.G[0]))));
const v3=exact('v3.logo','fbd164d3c2299303ce25b952882c372988da09ced3f6941a29197c116ae0249d');
const driver=locked('qa/logo_weave_ask_driver.logo','b71adacd9c3a79045d1e1941619ec1d6ed1d2c44');
const wrapper=locked('qa/logo_weave_ask_candidate.logo','b472c2ce9396751c427403928d9d245956baaf73');
locked('test/normative_reference.logo','1c6665771bcb1b1ebec5ee0be0b861bb1c3cf376');
locked('qa/logo_weave_ask_gate.js','0cde59bc807585c02be97f7f5e993ee2becd8337');
assert.equal(driver.match(/^  wx.ask.require /gm).length,24);
assert(wrapper.includes('localmake "stream monster.stage02.ask :ctx 4 32'));
let base=exact('proof/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
let top='';
if(dir==='fzb'){
  exact('qa/logo_weave_leading_zero_v1.logo','0affd7761ff1592dcb1b7f4d3ae4436b9060a0b40237668a921412c3d2741c81');
  const a='localmake "raw bi.mag.divmod bi.digits bi.abs :a bi.digits :d',b=a.replace('bi.mag.divmod','qa.fq.divmod');
  assert.equal(base.split(a).length,2);const t=base.replace(a,b);assert.equal(t.replace(b,a),base);base=t;
  top='load "qa/logo_weave_leading_zero_v1.logo\n';
}
top+='load "'+dir+'/arit.logo\n';
const insert='load "qa/logo_weave_factor_walk_v1.logo\nload "qa/logo_weave_factor_pack_v3.logo\nload "v3.logo\nload "'+dir+'/komenco.logo\nload "qa/logo_weave_ask_counts_v1.logo\n';
const head='make "WX.ASK.N 0';
assert.equal(driver.split(head).length,2);
const complete=top+driver.replace(head,insert+head);
assert.equal(complete.slice(top.length).replace(insert,''),driver);
let seed='make "FZ.V '+list(c.v)+'\nmake "FZ.G []\n';
for(const g of c.G.slice().reverse())seed+='make "FZ.G fput '+bi(BigInt(g))+' :FZ.G\n';
assert(!/rank|stream|WX_ASK|weave|:q\b/i.test(seed));
let src=complete.slice(0,complete.indexOf(head)),want='',checks=0;
function check(expr,answer){
  const tag='FZ_'+(++checks);
  src+='print (sentence ['+tag+'] (list ('+expr+')))\n';want+=tag+' '+answer+'\n';
}
check('equalp (qa.fz.initial :WX.CRT.V) :FZ.G','true');
check('equalp (qa.wx.dual :WX.CRT.V 0) (first :FZ.G)','true');
check('sum 0 :WX.CRT.HITS','1');
src+='make "saved :FZ.G\nmake "FZ.G butfirst :FZ.G\n';
check('qa.fz.initial :WX.CRT.V','[]');
src+='make "FZ.G :saved\nmake "FZ.G fput [1 [1]] (butfirst :saved)\n';
check('qa.fz.initial :WX.CRT.V','[]');
src+='make "FZ.G :saved\n';
const M=(1n<<127n)-1n,steps=new Set();
const norm=n=>(n-1n)%M+1n;
const results=[];
for(const [v,bowls,order] of [
  [[4,4],[3,1,7,8,2,6],[4,5,6,1,2,3]],
  [[4,5,4],[1,2,3,5,8,13],[1,2,3,5,6,4]],
  [[14,14,14,14,14],[2,3,5,7,11,17],[6,3,4,1,2,5]],
  [[15,13,16,15,13],[3,1,7,8,2,6],[4,5,6,1,2,3]]
]){
  const b=bowls.map(BigInt),next=order[(order.indexOf(4)+1)%6];
  const f=norm((b[3]+213n)**2n+179n*b[next-1]+32n);
  const step=norm((f+226n)**2n+193n*f+197n*b[5])%2n?1n:-1n;
  steps.add(Number(step));
  const n=countResidual(v,0);
  let p=1n,x=0n,width=0;
  do{x+=((f-1n+step*BigInt(width)+M)%M)*p;p*=M;width++;}while(p<n);
  const q=x<p-p%n?1n+x%n:step>0n?1n:n;
  let r=v.slice(),o=0,z=q,w=[];
  while(w.length<v.reduce((s,a)=>s+a,0)){
    const first=r.findIndex(Boolean);let ok=false;
    for(let j=first;j<r.length&&j<=o;j++){
      if(r[j]===1&&j!==first)continue;
      const a=r.slice();a[j]--;const no=Math.max(o,j+1),count=countResidual(a,no);
      if(z>count){z-=count;continue;}
      w.push(j);o=no;r=a;ok=true;break;
    }
    assert(ok);
  }
  assert.equal(z,1n);assert(valid(v,w));
  if(v.length===2){const a=literal(v);assert.equal(BigInt(a.length),n);assert.deepEqual(a[Number(q-1n)],w);}
  results.push({length:w.length,width,step:Number(step),digits:String(n).length});
  const sauce=list([list(b.map(bi)),list(order)]);
  const stream=list([bi(f),step]);
  src+='make "sauce '+sauce+'\nmake "v '+list(v)+'\nmake "ctx [[status SAUCE_ONLY] [sauceBowls '+list(b.map(bi))+'] [sauceOrder46 '+list(order)+']]\n';
  src+='make "got qa.wx.choose.weaving :ctx :v\n';
  want+='WX_ASK_PHASE_STREAM\nWX_ASK_PHASE_COUNT\nWX_ASK_PHASE_RANK\nWX_ASK_PHASE_UNRANK\n';
  check('first :got',stream);check('nr.ask :sauce 4 32',stream);
  check('item 2 :got',bi(n));check('item 3 :got',bi(q));check('item 4 :got',list(w.map(j=>j+1)));
  check('nr.choose.rank (nr.ask :sauce 4 32) (item 2 :got)',bi(q));
  check('qa.wx.rank :v (last :got)',bi(q));check('sum :fm.hits 0',w.length);check('sum :fm.misses 0',0);
}
assert.equal(steps.size,2);assert.deepEqual(results.map(x=>x.width),[1,1,2,2]);
for(const expr of ['qa.wx.choose.weaving [] [4 4]','qa.wx.choose.weaving :ctx [3 5]','qa.wx.choose.weaving :ctx [0 5]','qa.wx.rank [4 4] [2 2 2 2 1 1 1 1]','qa.wx.unrank [4 4] [1 [0]]','qa.wx.unrank [4 4] [1 [1 0]]','qa.wx.unrank [4 4] [1 [21]]','qa.fz.initial '+list(Array(47).fill(123))])check(expr,'[]');
src+='print [FZ_FIN]\nbye\n';want+='FZ_FIN\n';
const files={'arit.logo':base,'komenco.logo':seed,'walk.logo':src,'plena.logo':complete};
for(const [file,data] of Object.entries(files)){
  if(mode==='preti')fs.writeFileSync(dir+'/'+file,data,{flag:'wx'});
  else assert.equal(read(dir+'/'+file),data);
}
if(mode==='kontrolo'){
  const log=read(dir+'/walk.log'),m=JSON.parse(read(dir+'/walk.json'));
  assert(m.code===0&&m.wall>0&&m.wall<=180&&m.cpu>0&&m.va===2147483648&&m.rss>0&&m.rss<2097152);
  assert.equal(log,want);
  console.log(JSON.stringify({dir,checks,results,metrics:m,log:hash(log),files:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,hash(v)]))}));
  console.log('FZ_KUNLIGO_PASIS');
}
