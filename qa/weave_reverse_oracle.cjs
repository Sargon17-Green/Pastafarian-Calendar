#!/usr/bin/env node
// PROJECT_ID PC-BRANCH-DART-HEBREW; QA only, no production dependency.
// Independent reverse-word suffix oracle; NOT a canonical differential PASS.
// For a suffix reverse the word and relabel in reverse order. First positions
// of all remaining labels are then ordered. Last positions are ordered only
// for original unopened labels. Insert reversed labels in increasing order.
// With N prior tokens and first gap p, every prior first position <= p is
// eligible. Unrestricted k copies have C(N-p+k-1,k-1) distributions. If the
// final gap must contain this label, k>=2 gives C(N-p+k-2,k-2), and k=1 forces
// p=N. These coefficients count weak compositions, not production states.
// Rank/unrank uses direct child suffix counts, not production active factoring.
// Count supports up to 47 labels / 5778 tokens; rank/unrank are budgeted and
// may fail explicitly on large vectors. Never interpret a budget error as PASS.
// Input JSON: {"lengths":[4,5,...],"rank":"decimal","word":[1,2,...]}.
// Both rank and word optional; if both supplied require exact equality.
// Usage: node qa/weave_reverse_oracle.cjs --self-test
//        node qa/weave_reverse_oracle.cjs input.json
"use strict";
function reverseOracle(lengths, timeoutMs=1000000, maxCells=50000000) {
  if (!Array.isArray(lengths)||lengths.length<1||lengths.length>47||lengths.some(x=>!Number.isInteger(x)||x<1)||lengths.reduce((a,b)=>a+b,0)>5778) throw Error("invalid vector");
  const start=Date.now(); let cells=0;
  function tick(n=1){cells+=n;if(cells>maxCells||Date.now()-start>timeoutMs)throw Error("oracle resource budget exceeded");}
  function count(rem,opened,closed){
    if(closed===rem.length)return 1n;
    let n=rem[rem.length-1], dp=Array(n+1).fill(0n);dp[1]=1n;
    for(let i=rem.length-2;i>=closed;i--){
      const k=rem[i], mandatoryLast=i>=opened;
      const next=Array(n+k+1).fill(0n);
      // Reverse word and IDs. All first positions are ordered.
      // Unopened original labels additionally have ordered last positions.
      // Scan gaps right to left, using stars and bars for residual copies.
      let prefix=dp.reduce((a,b)=>a+b,0n), w=1n;
      for(let p=n;p>=0;p--){
        tick();
        next[p+1]=prefix*w;
        prefix-=dp[p];
        const d=n-p+1;
        if(mandatoryLast && k===1)w=0n;
        else w=w*BigInt(d+k-(mandatoryLast?2:1))/BigInt(d);
      }
      dp=next;n+=k;
    }
    return dp.reduce((a,b)=>a+b,0n);
  }
  function child(rem,o,c,i){
    if(rem[i]===0||i>o||(rem[i]===1&&i!==c))return null;
    const r=rem.slice();r[i]--;
    return [r,Math.max(o,i+1),c+(r[i]===0?1:0)];
  }
  const total=count(lengths,0,0);
  function walk(word,ordinal){
    let r=lengths.slice(),o=0,c=0,rank=1n;const result=[];
    const N=r.reduce((a,b)=>a+b,0);
    if(word!==null&&(!Array.isArray(word)||word.length!==N))throw Error("invalid word length");
    if(word===null&&(ordinal<1n||ordinal>total))throw Error("rank outside domain");
    for(let p=0;p<N;p++){
      tick();let chosen=false;
      for(let i=c;i<Math.min(o+1,r.length);i++){
        const s=child(r,o,c,i);if(!s)continue;
        if(word!==null&&i+1===word[p]){[r,o,c]=s;result.push(i+1);chosen=true;break;}
        if(word!==null&&i+1>word[p])break;
        const block=count(...s);
        if(word!==null){rank+=block;continue;}
        if(ordinal>block){ordinal-=block;continue;}
        [r,o,c]=s;result.push(i+1);chosen=true;break;
      }
      if(!chosen)throw Error("illegal word or rank exhaustion at "+p);
    }
    if(c!==lengths.length||(word===null&&ordinal!==1n))throw Error("nonterminal walk");
    return word===null?result:rank;
  }
  return {total,rank:word=>walk(word,0n),unrank:rank=>walk(null,BigInt(rank)),cells:()=>cells};
}
function selfTest(){
  let vectors=0,words=0,ranks=0;
  function brute(v){
    const out=[],r=v.slice(),w=[];
    function visit(){
      if(w.length===v.reduce((a,b)=>a+b,0)){
        const first=v.map((_,i)=>w.indexOf(i+1)),last=v.map((_,i)=>w.lastIndexOf(i+1));
        if(first.every((x,i)=>i===0||first[i-1]<x)&&last.every((x,i)=>i===0||last[i-1]<x))out.push(w.slice());
        return;
      }
      for(let i=0;i<r.length;i++)if(r[i]){r[i]--;w.push(i+1);visit();w.pop();r[i]++;}
    }visit();return out;
  }
  function check(v){
    const expected=brute(v),oracle=reverseOracle(v);
    if(oracle.total!==BigInt(expected.length))throw Error("count mismatch "+v);
    vectors++;words+=expected.length;
    for(let i=0;i<expected.length;i++){
      const rank=BigInt(i+1);
      if(oracle.rank(expected[i])!==rank||oracle.unrank(rank).join(",")!==expected[i].join(","))throw Error("rank mismatch "+v+" "+rank);
      ranks++;
    }
  }
  for(let a=1;a<=3;a++)for(let b=1;b<=3;b++)for(let c=1;c<=3;c++)check([a,b,c]);
  for(let a=1;a<=2;a++)for(let b=1;b<=2;b++)for(let c=1;c<=2;c++)for(let d=1;d<=2;d++)check([a,b,c,d]);
  check([1]);check([4,5]);check([4,4,4]);
  return {vectors,words,ranks};
}
function extendedSelfTest(){
  const exhaustive=selfTest();
  const vector=[4,5,6,7,8,9,10,11,12,13,14,15,16], o=reverseOracle(vector);
  const rank=o.total/3n, word=o.unrank(rank);
  if(o.rank(word)!==rank)throw Error("interior roundtrip failed");
  const large=reverseOracle(Array(47).fill(120));
  if(large.total<=1n)throw Error("large count invalid");
  return {exhaustive,interior:{vector,count:o.total.toString(),rank:rank.toString(),cells:o.cells()},largeCount:{months:47,days:5640,digits:large.total.toString().length,cells:large.cells()},canonicalDifferential:"NOT_RUN"};
}
module.exports={reverseOracle,extendedSelfTest};
if(require.main===module){
  try{
    if(process.argv.length!==3)throw Error("expected --self-test or JSON path");
    if(process.argv[2]==="--self-test"){
      console.log(JSON.stringify(extendedSelfTest()));
    }else{
      const fs=require("node:fs"),path=process.argv[2];
      if(fs.statSync(path).size>1000000)throw Error("input too large");
      const input=JSON.parse(fs.readFileSync(path,"utf8"));
      const budget=input.maxCells===undefined?50000000:input.maxCells;
      if(!Number.isInteger(budget)||budget<1||budget>50000000)throw Error("invalid cell budget");
      const o=reverseOracle(input.lengths,1000000,budget);
      const out={count:o.total.toString()};
      if(input.rank!==undefined){
        if(typeof input.rank!=="string"||!/^[0-9]+$/.test(input.rank))throw Error("rank must be decimal string");
        out.word=o.unrank(BigInt(input.rank));
      }
      if(input.word!==undefined){
        out.rank=o.rank(input.word).toString();
        if(input.rank!==undefined&&(BigInt(input.rank)!==BigInt(out.rank)||out.word.join(",")!==input.word.join(",")))throw Error("rank/word mismatch");
      }
      out.cells=o.cells();console.log(JSON.stringify(out));
    }
  }catch(e){console.error("ORACLE_ERROR "+e.message);process.exitCode=1;}
}
