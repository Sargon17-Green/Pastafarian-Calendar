'use strict';
// PC-BRANCH-LOGO-IDO. QA izolita por la plena trairo di la ankro.
// La desrango ricevas nur v, G e la rango obtenita de la diagnostiko.
// La retro-rango uzas la efektiva vorto di Logo e la tabelo di nombri.
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const {setupOracle}=require('./logo_weave_tail_oracle_v1.js');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const {valid}=require('./logo_weave_lexicographic_rank_v1.js');
const [mode,dir]=process.argv.slice(2);
const read=p=>fs.readFileSync(p,'utf8');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const exact=(p,h)=>{const s=read(p);assert.equal(sha(s),h,p);return s;};
const once=(s,a,b)=>{assert.equal(s.split(a).length,2,a);const r=s.replace(a,b);assert.equal(r.replace(b,a),s);return r;};
const write=(p,s)=>fs.writeFileSync(p,s,{flag:'wx'});
const parse=s=>s.split(' ').reduceRight((x,y)=>x*10000n+BigInt(y),0n);
function bi(x){assert(x>0n);const d=[];while(x){d.push(x%10000n);x/=10000n;}return '1 ['+d.join(' ')+']';}
const old='qa/logo_weave_integrated_gate_v2.js';
function overlay(){
  let s=read('qa/logo_weave_integrated_v2.logo');
  // La tri insertoj ne modifikas la aritmetiko o la testo di selekto.
  const a='    if and (:o = :k) (:left > 0) [';
  const b='    if :m = 1 [if :j <> :c [output []] make "c (:c + 1)]';
  const c='  localmake "n first :gs';
  s=once(s,a,'    if :decode [qa.fm.note :a :o (qa.ft.from :n :fm.cap)]\n'+a);
  s=once(s,b,'    if :decode [qa.fm.note :a :k (listtoarray (arraytolist :n) 0)]\n'+b);
  s=once(s,c,c+'\n  localmake "fm.cap (int (((count (bi.digits :n)) + 2) / 3))');
  return s+'\n'+read('qa/logo_weave_counts_v3.logo');
}
const extra=`make "v [2 2]
make "g qa.fw.start :v
print (sentence [FM_1] (qa.fm.unrank :v :g [1 [1]]))
print (sentence [FM_2] (qa.fm.rank :v :g [1 2 1 2]))
print (sentence [FM_3] :fm.misses)
print (sentence [FM_4] (qa.fm.rank :v :g [1 1 2 2]))
print (sentence [FM_5] (list (qa.fm.rank :v :g [1 2 2 1])))
print (sentence [FM_6] (qa.fm.rank [3 1] (qa.fw.start [3 1]) [1 1 1 2]))
print (sentence [FM_7] (list (qa.fm.unrank :v :g [1 [3]])))
print (sentence [FM_8] :fm.ready)
print (sentence [FM_9] (qa.fm.rank :v :g [1 2 1 2]))
print (sentence [FM_10] :fm.misses)
`;
const full=`make "fm.trace "true
print [FM_KOMENCO]
make "out qa.fm.unrank :v :gs :q
print [FM_DIREKTA_FIN]
print (sentence [FM_V] :out)
repeat :fm.len [print (sentence [FM_B] repcount (arraytolist (last (item repcount :fm.table))))]
print [FM_TABELO_FIN]
make "back qa.fm.rank :v :gs :out
print [FM_INVERSA_FIN]
print (sentence [FM_R] :back)
print (sentence [FM_H] :fm.hits)
print (sentence [FM_M] :fm.misses)
print [FM_FIN]
bye
`;
function driver(d){
  const micro=d==='v3m';
  const t=fs.mkdtempSync('fm_');
  let s;
  try{
    execFileSync(process.execPath,[old,'preti',micro?'mikra':'piloto',t]);
    s=once(read(t+'/walk.logo'),'load "qa/logo_weave_integrated_v2.logo\n','load "v3.logo\n');
  }finally{fs.rmSync(t,{recursive:true,force:true});}
  if(micro){
    assert.equal(s.split('qa.fj.rank').length,896);assert.equal(s.split('qa.fj.unrank').length,893);
    return once(s.replaceAll('qa.fj.rank','qa.fm.rank').replaceAll('qa.fj.unrank','qa.fm.unrank'),'print [FJ_FIN]',extra+'print [FJ_FIN]');
  }
  assert.equal(s.split('make "lim ').length,2);
  return s.slice(0,s.indexOf('make "lim '))+full;
}
function proof(rows){
  const D=exact('wf/diagnostic.log','be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
  const v=D.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number);
  const q=parse(D.match(/^WX_ASK_RANK 1 \[([0-9 ]+)\]$/m)[1]);
  const total=parse(D.match(/^WX_ASK_TOTAL 1 \[([0-9 ]+)\]$/m)[1]);
  const count=setupOracle(v),r=v.slice(),word=[],trace=crypto.createHash('sha256');
  const length=v.reduce((a,b)=>a+b,0);assert.equal(length,4244);
  let o=0,n=total,left=q,lo=1n,blocks=0,transition=0,open=0,first=0,other=0,limbs=0;
  assert.equal(total,countResidual(v,0));
  for(let i=0;i<length;i++){
    const c=r.findIndex(Boolean);let sum=0n,b=0n,j=-1,skip=0n;
    for(let k=c;k<=o&&k<r.length;k++)if(r[k]&&(k===c||r[k]>1)){
      const a=r.slice();a[k]--;const x=count(a,Math.max(o,k+1));blocks++;
      if(j<0&&left<=sum+x){j=k;b=x;skip=sum;}
      sum+=x;
    }
    assert.equal(sum,n);assert(j>=0&&b>0n);
    let p=0n;
    if(j===o){p=n-b;open++;}
    else if(j===c){first++;}
    else{
      const t=r.slice(0,j).reduce((a,b)=>a+b,0);
      const z=b*BigInt(t),den=BigInt(r[j]-1);assert(den>0n);
      assert.equal(z%den,0n);p=z/den;other++;
    }
    assert.equal(p,skip);lo+=p;left-=skip;assert(left>=1n&&left<=b);assert.equal(lo+left-1n,q);
    if(rows){
      const fields=rows[i].split(' ');
      assert.equal(fields[0],'FM_B');assert.equal(fields[1],String(i+1));
      const h=Number(fields[2]);assert(h>=1&&h<=564&&Number.isInteger(h));
      assert(fields.length>=h+3&&fields.length<=569);
      const actual=fields.slice(3,3+h);
      assert(actual.every(x=>/^(0|[1-9][0-9]{0,11})$/.test(x)));
      assert.notEqual(actual.at(-1),'0');
      assert(fields.slice(3+h).every(x=>/^(\[\]|0|[1-9][0-9]{0,11})$/.test(x)));
      assert.equal(BigInt(actual.reverse().map(x=>x.padStart(12,'0')).join('')),b,'FM_B '+(i+1));
    }
    trace.update([i+1,j+1,p,b,left].join(' ')+ '\n');
    limbs+=Math.ceil(String(b).length/12);
    word.push(j);r[j]--;o=Math.max(o,j+1);if(o===v.length&&!transition)transition=i+1;n=b;
  }
  assert.equal(lo,q);assert.equal(n,1n);assert.equal(left,1n);assert(valid(v,word));
  assert.equal(blocks,185514);assert.equal(open,v.length);
  const labels=word.map(x=>x+1);
  const summary={length,blocks,transition,open,first,other,limbs,trace:trace.digest('hex'),rank:sha(String(q)),word:sha(word.join(',')),labels:sha(labels.join(','))};
  assert.equal(summary.word,JSON.parse(read('wf/host.log').split('\n')[0]).weaveSHA256);
  assert.equal(summary.rank,'160ca5c4a8ee5d0ec29c583a0d7ab91a71d8be4b7dc4c139ebaae066596dcff3');
  const marks=[];for(let i=256;i<length;i+=256)marks.push('FM_N '+i);
  return {summary,log:['FM_KOMENCO',...marks,'FM_N '+length,'FM_DIREKTA_FIN','FM_V '+labels.join(' '),'FM_TABELO_FIN','FM_INVERSA_FIN','FM_R '+bi(q),'FM_H '+length,'FM_M 0','FM_FIN',''].join('\n')};
}
if(mode==='preti'){
  write('v3.logo',overlay());
  for(const d of ['v3m','v3f'])write(d+'/walk.logo',driver(d));
}else if(mode==='host'){
  console.log(JSON.stringify(proof().summary));console.log('FM_HOST_PASIS');
}else{
  assert.equal(mode,'kontrolo');assert(['v3m','v3f'].includes(dir));
  assert.equal(read('v3.logo'),overlay());const src=driver(dir);assert.equal(read(dir+'/walk.logo'),src);
  const m=JSON.parse(read(dir+'/walk.json')),micro=dir==='v3m';
  assert(m.code===0&&m.wall>0&&m.wall<=(micro?180:2400)&&m.cpu>0&&m.rss>0&&m.rss<2097152&&m.va===2147483648);
  const raw=read(dir+'/walk.log');let actual=raw,log,summary;
  if(micro){
    log=once(exact('join/walk.log','8dcdb6ef7e11f094e1831410f170743b36cd02446003b0985c9420d662bf0cb4'),'FJ_FIN\n',
      'FM_1 1 1 2 2\nFM_2 1 [2]\nFM_3 1\nFM_4 1 [1]\nFM_5 []\nFM_6 1 [1]\nFM_7 []\nFM_8 false\nFM_9 1 [2]\nFM_10 1\nFJ_FIN\n');
    summary={checks:2155};
  }else{
    const lines=raw.split('\n'),begin=lines.findIndex(x=>x.startsWith('FM_B ')),end=lines.indexOf('FM_TABELO_FIN');
    assert(begin>0&&lines[begin-1].startsWith('FM_V ')&&end-begin===4244);
    const rows=lines.splice(begin,end-begin);actual=lines.join('\n');
    ({log,summary}=proof(rows));
    let prev=-1;
    for(const s of log.split('\n').filter(l=>/^FM_(KOMENCO|N |DIREKTA_FIN|TABELO_FIN|INVERSA_FIN|FIN)/.test(l))){
      assert(m.marks[s]>prev&&m.marks[s]<=m.wall);prev=m.marks[s];
    }
  }
  assert.equal(sha(actual),sha(log));assert.equal(actual,log);
  console.log(JSON.stringify({summary,m,driver:sha(src),log:sha(raw),overlay:sha(overlay())}));
  console.log(micro?'FM_MIKRA_PASIS':'FM_PLENA_PASIS');
}
