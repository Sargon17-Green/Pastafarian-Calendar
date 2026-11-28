// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only full word comparison. Input: array of six exact HOST_AC1_STRUCTURE
// objects from job 141087663420 (source SHA 13c2db565c8432788248db4ae936b71e34829094).
// node tests/sm83_v32_full_words_qa.js [--max] < actual-structures.json
// Both walkers use the same child partition; different suffix count algorithms.
// No independent rederivation of actual ring ranks; compares supplied log ranks.
function loadWalkers(p,q){
 const direct=new Function(p+"\nreturn optimizedSuite(true);")();
 // Prior reverse QA has a nested walker; expose it before the test driver.
 const needle="let checks=0;";
 if(q.split(needle).length!==2)throw Error("reverse source adapter changed");
 const reverse=new Function(q.replace(needle,"return {walk,dist};"+needle)+"\nreturn reverseSuffixSuite([],false);")();
 return {direct,reverse};
}
function actualCompare(direct,reverse,a){
 const t=Date.now(),rank=BigInt(a.v32Rank),d=direct.walk(a.monthLengths,rank),mid=Date.now(),r=reverse.walk(a.monthLengths,rank,true);
 if(d.N!==BigInt(a.v32Count)||r.N!==d.N||d.word.join()!==r.word.join())throw Error("actual mismatch");
 let h=2166136261;for(const x of d.word)h=Math.imul(h^x,16777619)>>>0;
 return {L:d.word.length,hashFNV32:h.toString(16),directMs:mid-t,reverseMs:Date.now()-mid,directProducts:d.stats.ops,reverseProducts:r.stats.build+r.stats.eval,maxRowBytes:r.stats.maxRowBytes,wordEqual:true};
}
function maxCompare(direct,reverse){
 const L=[...Array(46).fill(123),120],t=Date.now(),N=direct.suffix(0,L,0,{slots:0,ops:0});
 // Greedy lex maximum for all lengths >=2: introduce all labels in ascending
 // order, consume all but one remaining copy in descending order, finish
 // last occurrences in ascending order. No rank algorithm in this oracle.
 const expected=L.map((_,i)=>i);
 for(let j=L.length-1;j>=0;j--)for(let k=0;k<L[j]-2;k++)expected.push(j);
 expected.push(...L.map((_,i)=>i));
 const r=reverse.walk(L,N,true);if(r.N!==N||r.word.join()!==expected.join())throw Error("full max mismatch");
 return {L:r.word.length,rankBits:N.toString(2).length,rank:"N",products:r.stats.build+r.stats.eval,maxRowBytes:r.stats.maxRowBytes,stateBytes:r.maxState,ms:Date.now()-t,wordEqual:true};
}
if(typeof require!=="undefined"&&require.main===module){
 const fs=require("fs"),path=require("path");
 const read=f=>fs.readFileSync(path.join(__dirname,f),"utf8");
 const {direct,reverse}=loadWalkers(read("sm83_v32_shared_prefix_qa.js"),read("sm83_v32_reverse_suffix_qa.js"));
 const raw=fs.readFileSync(0,"utf8").trim(),a=raw?JSON.parse(raw):[];
 if(a.length!==6&&!process.argv.includes("--max"))throw Error("expected six exact actual structures");
 for(let i=0;i<a.length;i++)console.log("HOST_V32_ACTUAL_WORD="+JSON.stringify({index:i,...actualCompare(direct,reverse,a[i])}));
 if(process.argv.includes("--max"))console.log("HOST_V32_FULL_MAX="+JSON.stringify(maxCompare(direct,reverse)));
}
