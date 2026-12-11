// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ወሰነ ዝክር በዘኢይትካከሉ ርዝመታት።
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const {stream} = require('./sm83_v32_boundary_polynomial_qa.js');
const raw=fs.readFileSync(path.join(__dirname,'sm83_v32_shared_prefix_qa.js'));
assert.equal(crypto.createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),
             '25ba632e849c71428dcb068b6176a0289bab2e7b');
const oracle = new Function(raw.toString()+'\nreturn optimizedSuite(true);')();
const S=1252,L=[...Array(34).fill(123),113,82,56,35,20,10,4,...Array(6).fill(4)];
assert.equal(L.length,47);
assert.equal(S+L.reduce((a,b)=>a+b,0),5778);
const {N,stats}=stream(S,L);
assert.equal(N,oracle.suffix(S,L,0,{slots:0,ops:0}));
const result={projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',schema:'sm83-v32-boundary-skew-v1',
  S,L,Nbits:N.toString(2).length,countSHA256:crypto.createHash('sha256').update(N.toString(16)).digest('hex'),
  stats,limitBytes:98134,oracleEqual:true,retainedWeightsFit:stats.peakLivePayload<=98134,
  targetNativeExecuted:false,fullStageAccepted:false};
fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));
