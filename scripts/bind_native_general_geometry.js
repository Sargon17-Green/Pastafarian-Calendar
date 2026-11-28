#!/usr/bin/env node
// QA only: bind actual Native lengths to exact host geometry fixtures.
"use strict";
const names=["year4999","year5001","creation_minus1234","creation_plus1234","year5002"];
const need=(b,m)=>{if(!b)throw Error(m)};
function bind(log,manifest,read){
 const rows=log.split(/\r?\n/).filter(s=>s.startsWith("NATIVE_GEOMETRY_LENGTHS "));
 need(rows.length===18,"native geometry row count");
 const map=new Map();
 for(const row of rows){
  need(/^NATIVE_GEOMETRY_LENGTHS(?: -?(?:0|[1-9][0-9]*))+$/.test(row),"geometry row syntax");
  const [c,t,op,cl,m,...l]=row.split(" ").slice(1).map(Number);
  need([c,t,op,cl,m,...l].every(Number.isSafeInteger),"integer range");
  need(m>=1&&m<=47&&l.length===m&&l.every(n=>n>=4&&n<=123),"geometry dimensions");
  need(op<t&&t<=cl&&l.reduce((a,b)=>a+b,0)===cl-op,"geometry interval");
  const key=[c,t].join(",");
  need(!map.has(key),"duplicate native case");
  map.set(key,{op,cl,m,bytes:[m,...l].join(" ")+"\n"});
 }
 need(manifest.oracleBlob==="e228f43f2d33b9af59c5fb232281ca403455ca5c"&&manifest.foundationSkipped===true,"manifest pin");
 need(Array.isArray(manifest.cases)&&manifest.cases.length===5,"manifest count");
 need(manifest.cases.map(x=>x.name).join()===names.join(),"manifest order");
 let total=0;
 const result=[];
 for(const x of manifest.cases){
  const row=map.get([x.c,x.t].join(","));
  need(row&&row.op===x.open&&row.cl===x.close&&row.m===x.months&&row.cl-row.op===x.days,"native case binding "+x.name);
  need(read(x)===row.bytes,"native/host geometry bytes mismatch "+x.name);
  total+=x.days;result.push([x,row.bytes]);
 }
 need(total===20763,"coverage");
 return result;
}

const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
need(process.argv.length===5,"usage: GEOMETRY_LOG HOST_FIXTURES NEW_DIR");
const [logPath,src,dst]=process.argv.slice(2);
const sha=b=>crypto.createHash("sha256").update(b).digest("hex");
const log=fs.readFileSync(logPath,"utf8");
need(log.split(/\r?\n/).filter(s=>s==="NATIVE_GENERAL_GEOMETRY_PASS cases=18 QA_ONLY").length===1,"native final marker");
const manifest=JSON.parse(fs.readFileSync(path.join(src,"manifest.json"),"utf8"));
const result=bind(log,manifest,x=>{
 const raw=fs.readFileSync(path.join(src,x.name+".geometry"));
 need(sha(raw)===x.geometrySHA256,"host geometry SHA "+x.name);
 return raw.toString("ascii");
});
fs.mkdirSync(dst);
for(const [x,bytes] of result){
 const file=path.join(dst,x.name+".geometry");
 fs.writeFileSync(file,bytes,{flag:"wx",encoding:"ascii"});
 need(sha(fs.readFileSync(file))===x.geometrySHA256,"staged native geometry SHA "+x.name);
 console.log("NATIVE_GEOMETRY_CHAIN_INPUT "+x.name+" "+x.geometrySHA256);
}
console.log("NATIVE_GEOMETRY_CHAIN_PASS cases=5 days=20763 FOUNDATION_SKIPPED");
