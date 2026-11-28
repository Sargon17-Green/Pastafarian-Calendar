#!/usr/bin/env node
// QA only: stage a five-group native join from actual native geometry and native words.
// Original host tuple values stay unchanged. Foundation H45 is excluded.
'use strict';
const need=(b,m)=>{if(!b)throw Error(m)};
const eq=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
const ints=s=>{need(/^-?(?:0|[1-9][0-9]*)(?: -?(?:0|[1-9][0-9]*))*$/.test(s),'integer syntax');const a=s.split(' ').map(Number);need(a.every(Number.isSafeInteger),'integer range');return a};
function stageGroup(host,native,word) {
 const [c,op,cl,y,m,k]=host.header,n=cl-op;
 need(eq(native.header,host.header),'native header mismatch');
 need(eq(native.geom,host.geom),'native cutlet/month geometry mismatch');
 need(word.length===n&&host.tuples.length===n,'word/day length');
 const rows=[native.header.join(' ')];
 for(let i=0;i<k+m;i++)rows.push(native.geom.slice(2*i,2*i+2).join(' '));
 for(let p=0;p<n;p++){
  const t=host.tuples[p];need(t.length===6&&word[p]>=1&&word[p]<=m&&word[p]===t[0],'native word ordinal mismatch');
  rows.push([word[p],...t.slice(1)].join(' '));
 }
 return rows;
}
function parseHost(raw) {
 const lines=raw.trimEnd().split('\n');need(lines.shift()==='6','host group count');
 const groups=[];let p=0;
 for(let i=0;i<6;i++){
  const header=ints(lines[p++]);need(header.length===6,'host header');const [c,op,cl,y,m,k]=header,n=cl-op;
  need(n>0&&n<=5778&&m>=1&&m<=47&&k>=1&&k<=17,'host dimensions');
  const geom=[];for(let j=0;j<m+k;j++){const a=ints(lines[p++]);need(a.length===2,'host geometry width');geom.push(...a)}
  const tuples=[];for(let j=0;j<n;j++){const a=ints(lines[p++]);need(a.length===6,'host tuple width');tuples.push(a)}
  groups.push({header,geom,tuples});
 }
 need(p===lines.length,'host trailing data');return groups;
}
function parseNative(log) {
 const rows=log.split(/\r?\n/).filter(s=>s.startsWith('NATIVE_TUPLE_GEOMETRY '));need(rows.length===18,'native row count');
 const map=new Map();
 for(const row of rows){
  const [c,t,op,cl,y,m,k,...geom]=ints(row.slice('NATIVE_TUPLE_GEOMETRY '.length));
  need(op<t&&t<=cl&&cl-op<=5778&&m>=1&&m<=47&&k>=1&&k<=17&&geom.length===2*(m+k),'native dimensions');
  const key=[c,t].join();need(!map.has(key),'duplicate native case');map.set(key,{header:[c,op,cl,y,m,k],geom});
 }
 return map;
}
function transformJoin(s) {
 const rep=(a,b)=>{need(s.split(a).length===2,'join source anchor');s=s.replace(a,()=>b)};
 rep('ng!=6','ng!=5');rep('days!=25007','days!=20763');
 rep('NATIVE_HOST_GEOMETRY_JOIN_PASS','NATIVE_LINKED_TUPLE_JOIN_PASS');
 return s;
}
function selfTest(){
 const h={header:[0,0,4,5000,1,1],geom:[4,7,4,9],tuples:[[1,5000,7,1,9,1],[1,5000,7,2,9,2],[1,5000,7,3,9,3],[1,5000,7,4,9,4]]};
 const n={header:h.header.slice(),geom:h.geom.slice()},w=[1,1,1,1];
 need(stageGroup(h,n,w).length===7,'positive');let negatives=0;
 for(const fn of [()=>stageGroup(h,{...n,header:[0,0,4,5001,1,1]},w),()=>stageGroup(h,{...n,geom:[4,8,4,9]},w),()=>stageGroup(h,{...n,geom:[4,7,4,10]},w),()=>stageGroup(h,n,[1,1,1]),()=>stageGroup(h,n,[1,1,2,1]),()=>parseNative(''),()=>transformJoin('ng!=6')]){
  let failed=false;try{fn()}catch(e){failed=true}need(failed,'negative accepted');negatives++;
 }
 return negatives;
}
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const blob=b=>crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
if(process.argv.length===3&&process.argv[2]==='--self-test'){console.log('HOST_LINKED_TUPLE_SELFTEST_PASS positive=1 negatives='+selfTest());process.exit(0)}
need(process.argv.length===7,'usage: JOIN_DIR GEOMETRY_LOG RANK_FIXTURES H_LEX_DIR NEW_DIR');
const [join,logFile,rankDir,lexDir,dst]=process.argv.slice(2);
const raw=fs.readFileSync(path.join(join,'fixture.txt'));
need(sha(raw)==='748afcc25b9cf0e7f7a870e0fa6747b95faa7f6baab6affe29d5a1cfd928bbca','host join fixture SHA');
const source=fs.readFileSync(path.join(__dirname,'verify_stage1_multivector_join.js'));
need(blob(source)==='0d427e79824292528ee97519bd54d64fdccc4476','join source pin');
const template=source.toString('utf8').match(/const sv=`([\s\S]*?)`;\nfs\.writeFileSync/);
need(template&&fs.readFileSync(path.join(join,'join.sv'),'utf8')===template[1],'generated join source mismatch');
const log=fs.readFileSync(logFile,'utf8');
need(log.split(/\r?\n/).filter(x=>x==='NATIVE_GENERAL_GEOMETRY_PASS cases=18 QA_ONLY').length===1,'native final marker');
const native=parseNative(log),host=parseHost(raw.toString('ascii'));
const manifest=JSON.parse(fs.readFileSync(path.join(rankDir,'manifest.json'),'utf8'));
const names=['year4999','year5001','creation_minus1234','creation_plus1234','year5002'];
const pins=['6a1f8b7536eb8fa908c9472a289c36b6c2e80ab8a882110b2fa39f95a742d675','48065ca44d184f2fe002edfcc79ff4ba1612b828dfed71a8afbacf4be1dcee24','705e7e4245ddde6b91291e1d78789b78243127a68d40621d2c256b81035c132a','13fe3563f6f829f1af164b11c847a24f3ba59302a1a4805a92daedfb7daa839b','93a05ffb9b7d66bf5d06e5e229fc69bc73bfba19ec5b3324247ef4f8a14ca200'];
need(manifest.oracleBlob==='e228f43f2d33b9af59c5fb232281ca403455ca5c'&&manifest.foundationSkipped===true&&manifest.cases.length===5,'manifest pin');
need(eq(manifest.cases.map(x=>x.name),names),'manifest names');
let lines=['5'],days=0;const used=new Set();
for(const [i,x] of manifest.cases.entries()){
 const matches=host.filter(g=>eq(g.header.slice(0,3),[x.c,x.open,x.close]));
 need(matches.length===1&&!used.has(matches[0]),'host group match');
 const h=matches[0];used.add(h);
 const n=native.get([x.c,x.t].join());need(n&&n.header[3]===x.year,'native group year');
 const word=fs.readFileSync(path.join(lexDir,x.name,'native.word'));need(sha(word)===pins[i]&&x.wordSHA256===pins[i],'native word SHA');
 need(word.length===x.days,'manifest days');lines.push(...stageGroup(h,n,word));days+=word.length;
 console.log('LINKED_TUPLE_INPUT '+x.name+' days='+word.length+' wordSHA='+pins[i]);
}
need(days===20763&&used.size===5,'coverage');
const remaining=host.filter(g=>!used.has(g));need(remaining.length===1&&eq(remaining[0].header.slice(0,4),[-15055671,-15057703,-15053459,5000]),'Foundation exclusion');
fs.mkdirSync(dst);const fixture=lines.join('\n')+'\n';
fs.writeFileSync(path.join(dst,'fixture.txt'),fixture,{flag:'wx'});fs.writeFileSync(path.join(dst,'join.sv'),transformJoin(template[1]),{flag:'wx'});
function run(label,cmd,args,marker){
 const p=cp.spawnSync(cmd,args,{cwd:dst,encoding:'utf8',timeout:60000,maxBuffer:1048576});
 const log=(p.stdout||'')+(p.stderr||'');fs.writeFileSync(path.join(dst,label+'.log'),log);
 need(!p.error&&!p.signal&&p.status===0&&(!marker||log.split(/\r?\n/).filter(x=>x===marker).length===1),label+' failure');
}
run('compile','iverilog',['-g2012','-s','multivector_join','-o','join.vvp','join.sv']);
run('runtime','vvp',['join.vvp'],'NATIVE_LINKED_TUPLE_JOIN_PASS days=20763 groups=5');
fs.unlinkSync(path.join(dst,'join.vvp'));
console.log('NATIVE_LINKED_TUPLE_GATE_PASS days=20763 groups=5 fields=103815 FOUNDATION_SKIPPED fixtureSHA='+sha(fixture));
