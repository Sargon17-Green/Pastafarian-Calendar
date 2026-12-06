// PC-BRANCH-LOGO-IDO | Staged v2 Native gate. Not wired to Actions yet.
// Keep original independent oracle and all 223 checks byte-exact.
// Prepare only once v1 run 47699209472 is terminal before enabling Native CI.
"use strict";
const fs = require("node:fs");
const cp = require("node:child_process");
const path = require("node:path");
const assert = require("node:assert/strict");
const locks = {
  "src/exact_integer.logo": "f2c1a8aa5822423402cd5825255891183f0fc83c",
  "src/stage02_context.logo": "f8451359e6ddcf38bb823ff2b78c9acbfbcf7830",
  "qa/logo_cutlet_partition_candidate.logo": "a5397270fdba58b364b5ff37bd07168662f17e4e",
  "qa/logo_month_geometry_candidate_v1.logo": "5619c662890146a27cd52e1284a43aa72fb6f1bc",
  "qa/logo_month_geometry_candidate_v2.logo": "99e8c1477500d997ab3f8885c54f699b96d04ac8",
  "qa/logo_month_geometry_oracle.js": "4481e686a80229553b224c8a2491fb1d806a7bfb"
};
const git = (...args) => cp.execFileSync("git",args,{encoding:"utf8"}).trim();
function checkLocks() {
  const head=git("rev-parse","HEAD");
  if(process.env.GITHUB_SHA) {
    assert.equal(head,process.env.GITHUB_SHA);
    assert.equal(process.env.GITHUB_REF,"refs/heads/qa/logo-ido-stage2-final-date-audit-20261205");
  } else assert.equal(git("rev-parse","--abbrev-ref","HEAD"),"qa/logo-ido-stage2-final-date-audit-20261205");
  cp.execFileSync("git",["merge-base","--is-ancestor","18b8750ace40d80ab228d654f806487f335fce6a","HEAD"]);
  cp.execFileSync("git",["diff","--exit-code","18b8750ace40d80ab228d654f806487f335fce6a","HEAD","--","src/","test/"]);
  for(const [p,h] of Object.entries(locks)){
    assert.equal(git("rev-parse","HEAD:"+p),h,p+" tracked blob");
    assert.equal(git("hash-object",p),h,p+" working blob");
  }
  return head;
}
function expectedCount(shard) {
  assert(/^(small|3[5-9]|4[0-7])$/.test(shard),"invalid shard");
  return shard==="small"?106:9;
}
function transform(original,shard) {
  const n=expectedCount(shard);
  assert(original.endsWith("\n"));
  const lines=original.slice(0,-1).split("\n");
  const load1='load "qa/logo_month_geometry_candidate_v1.logo';
  const load2='load "qa/logo_month_geometry_candidate_v2.logo';
  let seen=0, loads=0;
  const trace=[],reverse=[],out=[];
  for(const line of lines){
    if(line===load1){loads++;out.push(load2);reverse.push(load1);continue;}
    const m=line.match(/^if not \(equalp .*\) \[print \[MG_FAIL (\w+) (\d+) ([\w-]+)\] bye\]$/);
    if(m){
      assert.equal(m[1],shard);assert.equal(Number(m[2]),++seen);
      const begin="MG_BEGIN "+shard+" "+seen+" "+m[3];
      const end="MG_END "+shard+" "+seen+" "+m[3];
      trace.push(begin,end);
      out.push("print ["+begin+"]",line,"print ["+end+"]");
    }else assert(!line.includes("MG_FAIL"),"unrecognized assertion");
    if(line.startsWith("print [MG_PHASE "))trace.push(line.slice(7,-1));
    reverse.push(line);
    if(!m)out.push(line);
  }
  assert.equal(loads,1);assert.equal(seen,n);
  assert.equal(lines.filter(l=>l==="print [MG_NATIVE_CHECKS "+n+"]").length,1);
  assert.equal(lines.filter(l=>l==="print [MG_NATIVE_PASIS]").length,1);
  const driver=out.join("\n")+"\n";
  const restored=driver.split("\n").filter(l=>!/^print \[MG_(BEGIN|END) /.test(l)).map(l=>l===load2?load1:l).join("\n");
  assert.equal(restored,original,"reverse transform");
  assert.equal(reverse.join("\n")+"\n",original);
  trace.push("MG_NATIVE_CHECKS "+n,"MG_NATIVE_PASIS");
  return {driver,trace,n};
}
function prepare(shard,dir) {
  const head=checkLocks();
  fs.mkdirSync(dir,{recursive:true});
  const originalDir=path.join(dir,"original");
  const host=cp.execFileSync(process.execPath,["qa/logo_month_geometry_oracle.js",shard,originalDir],{encoding:"utf8"});
  const obj=JSON.parse(host);
  assert.deepEqual([obj.literalChecks,obj.boundChecks,obj.real,obj.shard,obj.checks],[692,5783,39,shard,expectedCount(shard)]);
  const raw=fs.readFileSync(path.join(originalDir,"driver.logo"),"utf8");
  const r=transform(raw,shard);
  assert.equal(fs.readFileSync(path.join(originalDir,"checks.txt"),"utf8"),String(r.n)+"\n");
  fs.writeFileSync(path.join(dir,"driver-v1.logo"),raw);
  fs.writeFileSync(path.join(dir,"driver.logo"),r.driver);
  fs.writeFileSync(path.join(dir,"checks.txt"),String(r.n)+"\n");
  fs.writeFileSync(path.join(dir,"expected-trace.txt"),r.trace.join("\n")+"\n");
  fs.writeFileSync(path.join(dir,"host.log"),host);
  fs.writeFileSync(path.join(dir,"source-sha.txt"),head+"\n");
  fs.writeFileSync(path.join(dir,"source-locks.json"),JSON.stringify(locks,null,2)+"\n");
  fs.writeFileSync(path.join(dir,"limits.txt"),"VA_KiB=2097152\nwall_seconds=2400\nshard="+shard+"\n");
  fs.rmSync(originalDir,{recursive:true});
}
function verify(shard,dir) {
  const head=checkLocks();
  assert.equal(fs.readFileSync(path.join(dir,"source-sha.txt"),"utf8"),head+"\n");
  const r=transform(fs.readFileSync(path.join(dir,"driver-v1.logo"),"utf8"),shard);
  assert.equal(fs.readFileSync(path.join(dir,"driver.logo"),"utf8"),r.driver);
  assert.equal(fs.readFileSync(path.join(dir,"expected-trace.txt"),"utf8"),r.trace.join("\n")+"\n");
  assert.equal(fs.readFileSync(path.join(dir,"native-exit.txt"),"utf8").trim(),"0");
  const log=fs.readFileSync(path.join(dir,"native.log"),"utf8");
  assert(!log.includes("MG_FAIL"));
  const trace=log.split(/\r?\n/).filter(l=>l.startsWith("MG_"));
  assert.deepEqual(trace,r.trace,"all ordered BEGIN/END, phase and terminal markers");
  console.log("MG_V2_TRACE_VERIFIED "+shard+" "+r.n);
}
if(require.main===module){
  const [mode,shard,dir]=process.argv.slice(2);
  assert(dir && ["prepare","verify"].includes(mode),"usage: node qa/logo_month_geometry_v2_gate.js prepare|verify SHARD DIR");
  if(mode==="prepare")prepare(shard,dir);else verify(shard,dir);
}
module.exports={transform,expectedCount};
