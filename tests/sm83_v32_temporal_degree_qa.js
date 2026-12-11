// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ወሰነ degree ለbinomial basis ዘጊዜ፤ አኮ ሙሉ አልጎሪዝም።
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const raw=fs.readFileSync(path.join(__dirname,'sm83_v32_shared_prefix_qa.js'));
assert.equal(crypto.createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),'25ba632e849c71428dcb068b6176a0289bab2e7b');
const oracle=new Function(raw.toString()+'\nreturn optimizedSuite(true);')();
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function factorial(n){let z=1n;for(let k=2;k<=n;k++)z*=BigInt(k);return z;}
function C(n,k){let z=1n;for(let j=1;j<=k;j++)z=z*BigInt(n-j+1)/BigInt(j);return z;}
function degree(L){let d=0,den=1n;for(let j=L.length-1;j>=0;j--){const v=L[j]-1;d+=v;den*=factorial(v-1)*BigInt(d);}const num=factorial(d);assert.equal(num%den,0n);return {d,top:num/den};}
function coefficients(values){const row=values.slice(),out=[];while(row.length){out.push(row[0]);for(let j=0;j<row.length-1;j++)row[j]=row[j+1]-row[j];row.pop();}return out;}
const cases=[];let evaluations=0;
function visit(L){
 const {d,top}=degree(L),values=Array.from({length:d+2},(_,x)=>oracle.suffix(x,L,0,{slots:0,ops:0})),a=coefficients(values);
 assert.equal(a[d],top);assert.equal(a[d+1],0n);
 for(const x of [0,1,d+2,20,100]){assert(x+L.reduce((s,v)=>s+v,0)<=5778);const expected=oracle.suffix(x,L,0,{slots:0,ops:0});
  assert.equal(a.reduce((s,v,k)=>s+(k<=x?C(x,k)*v:0n),0n),expected);evaluations++;
 }
 cases.push({lengths:L,degree:d,leadingNewton:top.toString(),coefficientSHA256:sha(a.map(x=>x.toString()).join(','))});
 if(L.length<3)for(let n=2;n<=4;n++)visit([...L,n]);
}
visit([]);
const input=JSON.parse(fs.readFileSync(process.argv[2])),large=[{tag:'L5778',lengths:[...Array(46).fill(123),120]},...input.actual.map(a=>({tag:'actual'+a.path,lengths:a.lengths}))].map(c=>{
 const {d,top}=degree(c.lengths);return {tag:c.tag,degree:d,coefficientCount:d+1,topBits:top.toString(2).length,topSHA256:sha(top.toString(16))};
});
const result={schema:'sm83-v32-temporal-degree-v1',projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',result:'PASS',
 sourceSHA:process.env.GITHUB_SHA||require('node:child_process').execFileSync('git',['rev-parse','HEAD'],{cwd:path.resolve(__dirname,'..'),encoding:'utf8'}).trim(),
 sourceSHA256:sha(fs.readFileSync(__filename)),oracleBlob:'25ba632e849c71428dcb068b6176a0289bab2e7b',cases:cases.length,evaluations,small:cases,large,
 claim:'EXACT_POLYNOMIAL_EXTENSION_DEGREE_AND_TOP_NEWTON_COEFFICIENT_ONLY',targetNativeExecuted:false,fullStageAccepted:false};
fs.writeFileSync(process.argv[3],JSON.stringify(result,null,2)+'\n');console.log('HOST_V32_TEMPORAL_DEGREE=PASS '+JSON.stringify({cases:cases.length,evaluations,large}));
