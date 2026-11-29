#!/usr/bin/env node
// QA only: compare every Native cutlet/month record against the pinned independent host oracle.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const ORACLE_BLOB='e228f43f2d33b9af59c5fb232281ca403455ca5c';
const GEOMETRY_BLOB='5c0cd3ff59e658285164fc243f47ec92270870eb';
const ANCHOR='check(left===0&&rank===1n,"composition residual");return {cut,open:gate(i),close:gate(j),m,lengths,monthNames,position:t-gate(i)}';
const TAIL='fullTest(console.log);\n';
const CASE_RE=/verify_geometry\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\);/g;
const need=(x,m)=>{if(!x)throw Error(m)};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const blob=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s,'utf8')+'\0').update(s,'utf8').digest('hex');
function parseCases(src){
 const a=[];CASE_RE.lastIndex=0;let m;
 while((m=CASE_RE.exec(src))){const [c,t,year,open,close,cutName,cutDay,months]=m.slice(1).map(Number);
  need([c,t,year,open,close,cutName,cutDay,months].every(Number.isSafeInteger),'case integer range');
  need(open<t&&t<=close&&close-open<=5778&&cutName>=1&&cutName<=17&&cutDay>=1&&cutDay<=close-open&&months>=1&&months<=47,'case bounds');
  a.push({c,t,year,open,close,cutName,cutDay,months});}
 need(a.length===18,'testbench must contain 18 verify_geometry cases');
 need(new Set(a.map(x=>x.c+','+x.t)).size===18,'duplicate testbench case');return a;
}
function parseNative(log){
 const lines=log.split(/\r?\n/);need(lines.filter(x=>x==='NATIVE_GENERAL_GEOMETRY_PASS cases=18 QA_ONLY').length===1,'Native final marker');
 const rows=lines.filter(x=>x.startsWith('NATIVE_TUPLE_GEOMETRY '));need(rows.length===18,'Native tuple row count');const map=new Map();
 for(const line of rows){const raw=line.slice(22);need(/^-?(?:0|[1-9][0-9]*)(?: -?(?:0|[1-9][0-9]*))*$/.test(raw),'tuple syntax');
  const v=raw.split(' ').map(Number);need(v.every(Number.isSafeInteger)&&v.length>=11,'tuple integer range');
  const [c,t,open,close,year,m,k]=v;need(open<t&&t<=close&&close-open<=5778&&m>=1&&m<=47&&k>=1&&k<=17&&v.length===7+2*(m+k),'tuple dimensions');
  const p=v.slice(7),cutlets=[],months=[];for(let i=0;i<k;i++)cutlets.push([p[2*i],p[2*i+1]]);for(let i=0;i<m;i++)months.push([p[2*(k+i)],p[2*(k+i)+1]]);
  const ends=cutlets.map(x=>x[0]),cn=cutlets.map(x=>x[1]),ml=months.map(x=>x[0]),mn=months.map(x=>x[1]);
  need(ends.every((x,i)=>x>(i?ends[i-1]:0)&&x<=close-open)&&ends[k-1]===close-open&&cn.every(x=>x>=1&&x<=17)&&new Set(cn).size===k,'cutlet structure');
  need(ml.every(x=>x>=4&&x<=123)&&ml.reduce((a,b)=>a+b,0)===close-open&&mn.every(x=>x>=1&&x<=47)&&new Set(mn).size===m,'month structure');
  const key=c+','+t;need(!map.has(key),'duplicate Native tuple');map.set(key,{c,t,open,close,year,m,k,cutlets,months});}
 return map;
}
function parseLengths(log){
 const rows=log.split(/\r?\n/).filter(x=>x.startsWith('NATIVE_GEOMETRY_LENGTHS '));need(rows.length===18,'Native length row count');const map=new Map();
 for(const line of rows){const raw=line.slice('NATIVE_GEOMETRY_LENGTHS '.length);need(/^-?(?:0|[1-9][0-9]*)(?: -?(?:0|[1-9][0-9]*))*$/.test(raw),'length syntax');const v=raw.split(' ').map(Number);
  need(v.every(Number.isSafeInteger)&&v.length>=6,'length integer range');const [c,t,open,close,m,...lengths]=v;
  need(m>=1&&m<=47&&lengths.length===m&&lengths.every(x=>x>=4&&x<=123)&&lengths.reduce((a,b)=>a+b,0)===close-open,'length structure');
  const key=c+','+t;need(!map.has(key),'duplicate length row');map.set(key,{open,close,m,lengths});}
 return map;
}
function runOracle(cases,source){
 need(blob(source)===ORACLE_BLOB,'oracle blob mismatch');need(source.split(ANCHOR).length===2&&source.endsWith(TAIL),'oracle anchor/tail drift');
 let code=source.replace(ANCHOR,'let a=i; const cutlets=parts.map((v,p)=>{a+=v;return [gate(a)-gate(i),names[p]]}); '+ANCHOR.replace('{cut,','{cut,cutlets,'));
 code=code.slice(0,-TAIL.length);const payload=cases.map(x=>({c:x.c,t:x.t}));
 const appended='\n(()=>{const cache=new Map([[0,F]]);return cases.map(({c,t})=>{const o=oracle(c,t,cache);return {c:c,t:t,cut:o.cut,cutlets:o.cutlets,open:o.open,close:o.close,m:o.m,lengths:o.lengths,monthNames:o.monthNames};});})()\n';
 return vm.runInNewContext(code+appended,{cases:payload},{timeout:110000});
}
function compare(cases,actual,lengths,expected){
 need(actual.size===18&&lengths.size===18&&expected.length===18,'18-case coverage');let cutletPairs=0,monthPairs=0;
 for(let i=0;i<18;i++){const c=cases[i],o=expected[i],key=c.c+','+c.t,n=actual.get(key),l=lengths.get(key);need(n&&l,'missing case '+key);
  need(o.cut[0]===c.year&&o.open===c.open&&o.close===c.close&&o.cut[1]===c.cutName&&o.cut[2]===c.cutDay&&o.m===c.months,'testbench/oracle mismatch '+key);
  need(n.open===o.open&&n.close===o.close&&n.year===o.cut[0]&&n.m===o.m&&n.k===o.cutlets.length,'Native header/oracle mismatch '+key);
  need(eq(n.cutlets,o.cutlets),'Native full cutlet partition/name mismatch '+key);
  const em=o.lengths.map((x,j)=>[x,o.monthNames[j]]);need(eq(n.months,em),'Native full month length/name mismatch '+key);
  need(l.open===n.open&&l.close===n.close&&l.m===n.m&&eq(l.lengths,n.months.map(x=>x[0])),'length stream mismatch '+key);
  cutletPairs+=n.k;monthPairs+=n.m;}
 return {cases:18,cutletPairs,monthPairs};
}
function selfTest(){
 const cs=[],tr=[],lr=[];for(let i=0;i<18;i++){const c=i,t=i+1,op=i,cl=i+5;cs.push('verify_geometry('+[c,t,5000,op,cl,1,1,1].join(',')+');');tr.push('NATIVE_TUPLE_GEOMETRY '+[c,t,op,cl,5000,1,1,5,1,5,1].join(' '));lr.push('NATIVE_GEOMETRY_LENGTHS '+[c,t,op,cl,1,5].join(' '));}
 const cases=parseCases(cs.join('\n')),log=[...tr,...lr,'NATIVE_GENERAL_GEOMETRY_PASS cases=18 QA_ONLY'].join('\n'),a=parseNative(log),l=parseLengths(log);
 const e=cases.map(c=>({cut:[5000,1,1],cutlets:[[5,1]],open:c.open,close:c.close,m:1,lengths:[5],monthNames:[1]}));need(compare(cases,a,l,e).cases===18,'positive self-test');let n=0;
 const reject=f=>{let bad=false;try{f()}catch(_){bad=true}need(bad,'negative escaped');n++;};
 reject(()=>parseNative([...tr.slice(1),...lr,'NATIVE_GENERAL_GEOMETRY_PASS cases=18 QA_ONLY'].join('\n')));
 reject(()=>parseNative([...tr,tr[0],...lr,'NATIVE_GENERAL_GEOMETRY_PASS cases=18 QA_ONLY'].join('\n')));
 reject(()=>parseNative([...tr,...lr].join('\n')));
 const bad=new Map(a);bad.set('0,1',{...a.get('0,1'),cutlets:[[4,1]]});reject(()=>compare(cases,bad,l,e));
 const bad2=new Map(a);bad2.set('0,1',{...a.get('0,1'),months:[[4,1]]});reject(()=>compare(cases,bad2,l,e));
 console.log('HOST_NATIVE_GEOMETRY_ORACLE_SELFTEST_PASS positive=1 negatives='+n+' NATIVE_NOT_RUN');
}
function main(){
 if(process.argv.length===3&&process.argv[2]==='--self-test')return selfTest();need(process.argv.length===3,'usage: LOG_PATH | --self-test');
 const root=path.resolve(__dirname,'..'),log=fs.readFileSync(path.resolve(process.argv[2]),'utf8');
 const oracle=fs.readFileSync(path.join(root,'scripts','stage1_multivector_full_oracle.js'),'utf8');
 const bench=fs.readFileSync(path.join(root,'tests','tb_native_general_geometry.sv'),'utf8');need(blob(bench)===GEOMETRY_BLOB,'geometry testbench blob mismatch');
 const cases=parseCases(bench),a=parseNative(log),l=parseLengths(log),e=runOracle(cases,oracle),r=compare(cases,a,l,e);
 console.log('NATIVE_GEOMETRY_ORACLE_MATCH cases='+r.cases+' cutletPairs='+r.cutletPairs+' monthPairs='+r.monthPairs+' oracleBlob='+ORACLE_BLOB+' QA_ONLY');
}
main();
