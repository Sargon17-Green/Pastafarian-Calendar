'use strict';
// PC-BRANCH-LOGO-IDO | Ligar separita pruvi sen konfundar la fonto di singla parto.
// Modo "provizora" kontrolas nur FT_1. Modo "fina" examinas du finita proci.
// Nula generaco di Native-logu. Nula aprobo di ASK o di Stadio 2.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const {setupOracle}=require('./logo_weave_tail_oracle_v1.js');
const {valid}=require('./logo_weave_lexicographic_rank_v1.js');
const {chooseRank}=require('./logo_weave_factor_host_v1.js');
const [mode,crt,tail,front]=process.argv.slice(2);
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const read=(d,p)=>fs.readFileSync(d+'/'+p,'utf8');
assert(['provizora','fina'].includes(mode));
const log=read(crt,'diagnostic.log');
assert.equal(sha(log),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
function val(key){
  const row=log.split('\n').find(x=>x.startsWith('WX_ASK_'+key+' '));
  return row.match(/\[([0-9 ]+)\]/)[1].split(' ').reduceRight((n,x)=>n*10000n+BigInt(x),0n);
}
const list=a=>'['+a.join(' ')+']';
function digits(x){
  const a=[];assert(x>0n);
  while(x){a.push(x%10000n);x/=10000n;}
  return '1 '+list(a);
}
const v=log.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number);
const start=val('RANK'),N=val('TOTAL'),step=BigInt(log.match(/^WX_ASK_STREAM_STEP (-?\d+)$/m)[1]);
assert.equal(chooseRank(val('STREAM_FIRST'),step,N),start);
assert.equal(countResidual(v,0),N);
const raw=read(tail,'walk.log'),lines=raw.split('\n');
const suffix=lines[0].match(/^FT_1 \[\[([0-9 ]+)\] \[1 \[1\]\] \[1 \[1\]\]\]$/)[1].split(' ').map(Number);
assert.equal(suffix.length,3989);
const r=v.slice(),w=[],count=setupOracle(v);
let n=N,o=0,rem=start,lo=1n,blocks=0,split;
for(let i=0;i<4244;i++){
  const c=r.findIndex(Boolean);
  let sum=0n,j=-1,k=0n;
  for(let b=c;b<r.length&&b<=o;b++){
    if(b!==c&&r[b]===1)continue;
    const a=r.slice();a[b]--;
    const child=count(a,Math.max(o,b+1));
    assert(child>0n);blocks++;
    sum+=child;
    if(j<0){
      if(rem<=child){j=b;k=child;}else{lo+=child;rem-=child;}
    }
  }
  assert.equal(sum,n);assert(j>=0&&rem>0n&&rem<=k);
  assert.equal(lo+rem-1n,start);
  if(i>=255)assert.equal(j+1,suffix[i-255]);
  w.push(j+1);r[j]--;o=Math.max(o,j+1);n=k;
  if(i<254)assert(o<45);
  if(i===254){
    assert.equal(o,45);assert.equal(countResidual(r,o),n);
    split={lo,q:rem,n,blocks,prefix:w.slice(),r:r.slice()};
  }
}
assert.equal(n,1n);assert.equal(rem,1n);assert.equal(lo,start);assert.equal(blocks,185514);
const zero=w.map(j=>j-1);
assert(valid(v,zero));assert(r.every(x=>x===0));
const digest=sha(zero.join(','));
assert.equal(digest,'b3447e63e36a9a66298c1b327a77f672a40127de1b57f2150992a27cfd07da5f');
const driver=read(tail,'walk.logo');
assert.equal(sha(driver),'1938e71c384f4d16ee572e55ba568b186481e41edb27b34d958014be7661e208');
assert.equal(sha(read(tail,'bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
assert.equal(sha(read(tail,'diagnostic.log')),sha(log));
const t='qa.ft.walk '+list(split.r)+' ['+digits(split.n)+'] ';
assert(driver.split('\n').includes('make "t '+t+'['+digits(split.q)+'] "true 3989'));
assert(driver.split('\n').includes('print (sentence [FT_2] (list ('+t+'(first :t) "false 3989)))'));
const result={mode,blocks,prefixBlocks:split.blocks,suffixBlocks:blocks-split.blocks,
  from:256,through:4244,word:digest,rank:sha(String(start)),residual:sha(String(split.q)),
  size:sha(String(split.n)),lower:sha(String(split.lo)),suffix:sha(suffix.join(',')),forward:sha(lines[0]+'\n')};
if(mode==='fina'){
  assert.equal(read(front,'source-sha.txt').trim(),'75e20dbdd786b6a2ec4f0d5e4d4ab3e86bdb6c3f');
  assert.equal(read(front,'ucblogo-sha.txt').trim(),'a0215433f07384e4c42fe247525867f11e6f32f7');
  const fp=read(front,'walk.log'),p=fp.split('\n');
  const {execFileSync}=require('node:child_process');
  for(const dir of [crt,front])execFileSync('sha256sum',['-c','manifest.sha256'],{cwd:dir,stdio:'pipe'});
  assert.equal(sha(read(front,'bi-optimized.logo')),sha(read(tail,'bi-optimized.logo')));
  // Rekreez la du programi. Nur la chefa voyo dil unesma load diferas.
  const work=fs.mkdtempSync('provizo-');
  try{
    for(const which of [front,tail]){
      const tag=which===front?'fp':'ft',tmp=work+'/'+tag;
      fs.mkdirSync(tmp);
      fs.copyFileSync(which+'/bi-optimized.logo',tmp+'/bi-optimized.logo');
      if(which===tail)fs.copyFileSync(which+'/diagnostic.log',tmp+'/diagnostic.log');
      const args=which===front?['qa/logo_weave_factor_prefix_gate_v2.js','preti','reala',tmp,'255',crt,'v3']:
        ['qa/logo_weave_open_tail_gate_v1.js','preti',tmp,'plena'];
      execFileSync(process.execPath,['--max-old-space-size=960',...args],{timeout:180000});
      const src=read(tmp,'walk.logo'),original=read(which,'walk.logo');
      const path=which===front?'/home/runner/work/_temp/wf':'tailfull';
      assert(src.startsWith('load "'+tmp+'/bi-optimized.logo\n'));
      assert.equal(sha(src.replace('load "'+tmp+'/','load "'+path+'/')),sha(original));
    }
  }finally{fs.rmSync(work,{recursive:true,force:true});}
  const resource=read(front,'resource.log'),outer=read(front,'native-exit.txt').trim();
  assert(['0','1','124'].includes(outer));
  assert.equal(resource.match(/Exit status: (\d+)/)[1],outer);
  assert(resource.includes('timeout -k 5s 2400s python3 qa/logo_weave_factor_prefix_meter_v3.py'));
  const clock=resource.match(/Elapsed .*?\): ([0-9:.]+)/)[1].split(':').reduce((x,y)=>60*x+Number(y),0);
  const peak=Number(resource.match(/Maximum resident set size \(kbytes\): (\d+)/)[1]);
  assert(clock>0&&peak>0&&peak<2097152);
  result.wrapper={exit:Number(outer),clock,peak};
  const steps=b=>Array.from({length:15},(_,i)=>'FP_PASO '+b+' '+(16*(i+1)));
  const prefix=['FP_KOMENCO',...steps('true'),'FP_V '+split.prefix.join(' '),
    'FP_Q '+digits(split.q),'FP_N '+digits(split.n),...steps('false'),
    'FP_RETRO '+split.prefix.join(' '),'FP_LO '+digits(split.lo),'FP_GRANDESO '+digits(split.n),'FP_FIN',''];
  const suffixLines=[lines[0],'FT_2 ['+list(suffix)+' ['+digits(split.q)+'] [1 [1]]]','FT_FIN',''];
  function outcome(dir,text,expect,ok,verify){
    const m=fs.existsSync(dir+'/walk.json')?JSON.parse(read(dir,'walk.json')):null;
    const required=expect.join('\n');
    let complete=false;
    if(m?.code===0&&(dir!==front||outer==='0')){
      assert.equal(sha(text),sha(required));
      assert(m.cpu>0&&m.wall>0&&m.wall<=2400&&m.va===2147483648&&m.rss>0&&m.rss<2097152);
      const a=read(dir,'verify.log').trimEnd().split('\n');
      assert.equal(a.length,2);assert.equal(a[1],ok);
      const meta=JSON.parse(a[0]);
      assert.deepEqual(meta.metrics,m);assert.equal(meta.raw,sha(text));
      assert.equal(meta.driver,sha(read(dir,'walk.logo')));verify(meta);
      complete=true;
    } else {
      // La ekstera limo povas interruptar Python ante la mezur-dosiero.
      // Nula konkluzo pri mankanta linio, nek pri nefinita marko.
      assert(required.startsWith(text)&&text.length>0);
      if(dir===front){
        assert(clock>=2399&&clock<2420);
        assert(outer==='124'||(outer==='1'&&m?.code===124));
      }else assert.equal(m?.code,124);
      if(m){
        assert(m.wall>=2399&&m.wall<2420&&m.cpu>0&&m.va===2147483648&&m.rss>0&&m.rss<2097152);
      }
    }
    return {complete,exit:m?.code??null,lines:text.split('\n').length-1,log:sha(text)};
  }
  result.front=outcome(front,fp,prefix,'FP_INTERVALO_PASIS',a=>{
    assert.equal(a.blocks,split.blocks);assert.equal(a.residual,result.residual);assert.equal(a.size,result.size);
    assert.equal(a.lower,result.lower);assert.deepEqual(a.word,split.prefix);
  });
  result.tail=outcome(tail,raw,suffixLines,'FT_PASIS',a=>{
    assert.equal(a.kind,'plena');assert.equal(a.probes.length,1);
    const b=a.probes[0];assert.equal(b.blocks,result.suffixBlocks);
    assert.equal(b.n,result.size);assert.equal(b.q,result.residual);assert.equal(b.word,result.suffix);
  });
  result.prefixForward=p.slice(0,-1).includes('FP_N '+digits(split.n));
  result.bothDirections=result.front.complete&&result.tail.complete;
}
console.log(JSON.stringify(result));
console.log(mode==='provizora'?'FT_1_KONTROLITA':result.bothDirections?'DU_APARTA_TRAIRI_KONKORDAS':'PARTALA_KONTROLO');
