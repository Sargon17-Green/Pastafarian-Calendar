'use strict';
// PC-BRANCH-LOGO-IDO | Konservar la partala logu e testar nur la mankanta bloki.
// La generatoro reconstruas la sama programo en vakua provizora dosieruyo.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const [mode,rest]=process.argv.slice(2);
assert(/^[a-zA-Z0-9_-]+$/.test(rest)&&rest!=='ceiling');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const read=p=>fs.readFileSync(p,'utf8');
const first=JSON.parse(read('ceiling/walk.json'));
const log=read('ceiling/walk.log'),original=read('ceiling/walk.logo');
assert.equal(sha(original),'b4fc47a3fd9b38ec6c8a5a709cbc05861ff9aa43bf7e7da446393bcfb17241fe');
assert.equal(first.code,124);assert(first.cpu>0&&first.wall>=180&&first.wall<190&&first.rss>0&&first.rss<2097152&&first.va===2147483648);
assert.equal(sha(read('ceiling/bi-optimized.logo')),'3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
const rows=original.split('\n'),commands=rows.filter(x=>x.startsWith('print (sentence [FC_'));
const tags=commands.map(x=>x.match(/^print \(sentence \[(FC_[0-9]+)\]/)[1]);
assert.deepEqual(tags,['FC_5778','FC_5779',...Array.from({length:47},(_,i)=>'FC_'+(i+1))]);
const expected=tags.map(t=>t+(t==='FC_5779'?' false':' true')+'\n');
const done=log.split('\n').length-1;
assert(done>2&&done<tags.length);assert.equal(log,expected.slice(0,done).join(''));
const remove=new Set(commands.slice(0,done));
const src=rows.filter(x=>!remove.has(x)).join('\n');
assert.equal(src.split('print (sentence [FC_').length-1,49-done);
if(mode==='preti'){
  fs.mkdirSync(rest);
  fs.writeFileSync(rest+'/walk.logo',src,{flag:'wx'});
  console.log(JSON.stringify({from:done-1,to:47}));
}else{
  assert.equal(mode,'kontrolo');
  assert.equal(sha(read(rest+'/walk.logo')),sha(src));
  const raw=read(rest+'/walk.log'),m=JSON.parse(read(rest+'/walk.json'));
  assert.equal(raw,expected.slice(done).join('')+'FC_FIN\n');
  assert.equal(log+raw,expected.join('')+'FC_FIN\n');
  assert(m.code===0&&m.wall>0&&m.wall<=180&&m.cpu>0&&m.va===2147483648&&m.rss>0&&m.rss<2097152);
  const temp=fs.mkdtempSync('fc-rekreo-');
  try {
    fs.mkdirSync(temp+'/ceiling');
    fs.copyFileSync('ceiling/bi-optimized.logo',temp+'/ceiling/bi-optimized.logo');
    execFileSync(process.execPath,['--max-old-space-size=920',__dirname+'/logo_weave_ceiling_gate_v1.js','preti','ceiling'],{cwd:temp,timeout:90000});
    assert.equal(sha(read(temp+'/ceiling/walk.logo')),sha(original));
  }finally{fs.rmSync(temp,{force:true,recursive:true});}
  console.log(JSON.stringify({length:5778,remaining:5731,blocks:47,domain:2,partial:done-2,continued:49-done,
    first,second:m,firstLog:sha(log),secondLog:sha(raw),firstDriver:sha(original),secondDriver:sha(src)}));
  console.log('FC_RESTO_PASIS');
}
