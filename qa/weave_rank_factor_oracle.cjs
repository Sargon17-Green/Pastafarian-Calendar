#!/usr/bin/env node
// PROJECT_ID PC-BRANCH-DART-HEBREW; QA only; no production imports.
// Independent rank oracle: reverse-word DP for unopened suffixes plus a
// binomial-product count for active-only words. The original full reverse DP
// remains a separate oracle and is used for exhaustive small-domain checks.
"use strict";

function reverseRankOracle(lengths, word, timeoutMs=1000000, maxCells=50000000) {
  if (!Array.isArray(lengths) || lengths.length < 1 || lengths.length > 47 ||
      lengths.some(x => !Number.isInteger(x) || x < 1) ||
      lengths.reduce((a,b)=>a+b,0) > 5778) throw Error("invalid vector");
  const m=lengths.length, days=lengths.reduce((a,b)=>a+b,0);
  if (!Array.isArray(word) || word.length!==days ||
      word.some(x=>!Number.isInteger(x)||x<1||x>m)) throw Error("invalid word");
  const start=Date.now(); let cells=0;
  function tick(n=1) {
    cells+=n;
    if(cells>maxCells || Date.now()-start>timeoutMs)
      throw Error("oracle resource budget exceeded");
  }
  function sum(values) {
    let total=0n;
    for(const value of values){tick();total+=value;}
    return total;
  }
  function choose(n,k) {
    if(k<0||k>n)return 0n;
    k=Math.min(k,n-k);
    let result=1n;
    for(let i=1;i<=k;i++){
      tick();
      result=result*BigInt(n-k+i)/BigInt(i);
    }
    return result;
  }
  function buildUnopened(opened) {
    if(opened===m)return {opened,n:0,dp:[1n],total:1n};
    let n=lengths[m-1], dp=Array(n+1).fill(0n); dp[1]=1n;
    for(let i=m-2;i>=opened;i--){
      const k=lengths[i], next=Array(n+k+1).fill(0n);
      let prefix=sum(dp), w=1n;
      for(let p=n;p>=0;p--){
        tick();
        next[p+1]=prefix*w;
        prefix-=dp[p];
        const d=n-p+1;
        if(k===1)w=0n;
        else w=w*BigInt(d+k-2)/BigInt(d);
      }
      dp=next;n+=k;
    }
    return {opened,n,dp,total:sum(dp)};
  }
  function unopenedFactor(suffix,activeLength) {
    if(suffix.opened===m)return 1n;
    if(activeLength===0)return suffix.total;
    let prefix=sum(suffix.dp),w=1n,total=0n;
    for(let p=suffix.n;p>=0;p--){
      tick();
      total+=prefix*w;
      prefix-=suffix.dp[p];
      const d=suffix.n-p+1;
      w=w*BigInt(d+activeLength-1)/BigInt(d);
    }
    return total;
  }
  function activeStats(active) {
    const k=active.length,prefix=Array(k).fill(0);
    let s=0;
    for(let i=0;i<k;i++){tick();s+=active[i];prefix[i]=s;}
    const tailNum=Array(k+1).fill(1n),tailDen=Array(k+1).fill(1n);
    for(let t=k-1;t>=1;t--){
      tick();
      tailNum[t]=tailNum[t+1]*BigInt(prefix[t-1]);
      tailDen[t]=tailDen[t+1]*BigInt(prefix[t]-1);
    }
    return {prefix,tailNum,tailDen};
  }
  function exactRatio(base,numerator,denominator){
    const product=base*numerator;
    if(product%denominator!==0n)throw Error("non-integral active child count");
    return product/denominator;
  }
  function activeChildCount(parentCount,active,stats,j){
    tick();
    const k=active.length;
    if(j<0||j>=k||active[j]===0||(j>0&&active[j]===1))
      throw Error("illegal active child");
    const {prefix,tailNum,tailDen}=stats;
    if(j===0){
      if(active[0]>1)return exactRatio(parentCount,tailNum[1],tailDen[1]);
      if(k===1)return 1n;
      const firstTerm=choose(prefix[1]-1,active[1]-1);
      return exactRatio(parentCount/firstTerm,tailNum[2],tailDen[2]);
    }
    const numerator=BigInt(active[j]-1)*tailNum[j+1];
    const denominator=BigInt(prefix[j]-1)*tailDen[j+1];
    return exactRatio(parentCount,numerator,denominator);
  }

  let rem=lengths.slice(),opened=0,closed=0,activeCount=1n,rank=1n;
  let suffix=buildUnopened(0);
  const total=suffix.total;
  for(let pos=0;pos<days;pos++){
    tick();
    const chosen=word[pos]-1;
    if(chosen<closed||chosen>opened||chosen>=m)
      throw Error("illegal word at "+pos);
    const active=rem.slice(closed,opened);
    tick(active.length);
    const activeLength=active.reduce((a,b)=>a+b,0);
    const activeBefore=Math.min(chosen,opened)-closed;
    let stats=null;
    if(activeBefore>0){
      if(!suffix||suffix.opened!==opened)suffix=buildUnopened(opened);
      const factor=unopenedFactor(suffix,activeLength-1);
      stats=activeStats(active);
      let activeBlocks=0n;
      for(let j=0;j<activeBefore;j++){
        if(j>0&&active[j]===1)continue;
        activeBlocks+=activeChildCount(activeCount,active,stats,j);
      }
      rank+=activeBlocks*factor;
    }
    if(chosen<opened){
      const j=chosen-closed;
      if(j<0||j>=active.length||rem[chosen]===0||
          (rem[chosen]===1&&chosen!==closed))
        throw Error("illegal active child at "+pos);
      if(stats===null)stats=activeStats(active);
      activeCount=activeChildCount(activeCount,active,stats,j);
      rem[chosen]--;
      if(rem[chosen]===0){
        if(chosen!==closed)throw Error("out-of-order close at "+pos);
        closed++;
      }
    }else{
      if(chosen!==opened||rem[chosen]===0||
          (rem[chosen]===1&&chosen!==closed))
        throw Error("illegal open at "+pos);
      const copies=rem[chosen];
      rem[chosen]--;
      opened++;
      if(rem[chosen]===0){
        if(chosen!==closed)throw Error("out-of-order singleton close at "+pos);
        closed++;
        activeCount=1n;
      }else{
        activeCount*=choose(activeLength+copies-2,copies-2);
      }
      suffix=null;
    }
  }
  if(closed!==m||opened!==m||rank<1n||rank>total)
    throw Error("nonterminal rank walk");
  return {count:total,rank,cells,elapsedMs:Date.now()-start};
}

function bruteWords(lengths){
  const m=lengths.length,remaining=lengths.slice(),word=[],out=[];
  const days=lengths.reduce((a,b)=>a+b,0);
  function visit(){
    if(word.length===days){
      const first=Array(m).fill(-1),last=Array(m).fill(-1);
      for(let i=0;i<word.length;i++){
        const x=word[i]-1;if(first[x]<0)first[x]=i;last[x]=i;
      }
      for(let i=0;i<m-1;i++)
        if(first[i]>=first[i+1]||last[i]>=last[i+1])return;
      out.push(word.slice());return;
    }
    for(let i=0;i<m;i++)if(remaining[i]){
      remaining[i]--;word.push(i+1);visit();word.pop();remaining[i]++;
    }
  }
  visit();return out;
}
function selfTest(){
  const {reverseOracle}=require("./weave_reverse_oracle.cjs");
  let vectors=0,words=0,ranks=0,slowCells=0,fastCells=0;
  function check(v){
    const expected=bruteWords(v),slow=reverseOracle(v);
    if(slow.total!==BigInt(expected.length))
      throw Error("full-DP count mismatch "+v);
    vectors++;words+=expected.length;
    for(let i=0;i<expected.length;i++){
      const slowRank=slow.rank(expected[i]);
      const fast=reverseRankOracle(v,expected[i]);
      if(slowRank!==BigInt(i+1)||fast.rank!==slowRank||
          fast.count!==slow.total)
        throw Error("rank mismatch "+v+" #"+(i+1));
      fastCells+=fast.cells;ranks++;
    }
    slowCells+=slow.cells();
  }
  for(let a=1;a<=3;a++)for(let b=1;b<=3;b++)for(let c=1;c<=3;c++)
    check([a,b,c]);
  for(let a=1;a<=2;a++)for(let b=1;b<=2;b++)
    for(let c=1;c<=2;c++)for(let d=1;d<=2;d++)
      check([a,b,c,d]);
  check([1]);check([4,5]);check([4,4,4]);
  const interior=[4,5,6,7,8,9,10,11,12,13,14,15,16];
  const slowInterior=reverseOracle(interior);
  const interiorRank=slowInterior.total/3n;
  const interiorWord=slowInterior.unrank(interiorRank);
  const fastInterior=reverseRankOracle(interior,interiorWord);
  if(fastInterior.rank!==interiorRank||fastInterior.count!==slowInterior.total)
    throw Error("interior rank mismatch");
  slowCells+=slowInterior.cells();fastCells+=fastInterior.cells;
  const large=Array(47).fill(120);
  const largeWord=large.flatMap((n,i)=>Array(n).fill(i+1));
  const slowLarge=reverseOracle(large);
  const fastLarge=reverseRankOracle(large,largeWord);
  if(fastLarge.count!==slowLarge.total||fastLarge.rank!==1n)
    throw Error("large-vector rank mismatch");
  slowCells+=slowLarge.cells();fastCells+=fastLarge.cells;
  return {
    self_test:"PASS",vectors,words,ranks,slow_cells:slowCells,
    fast_cells:fastCells,cells:slowCells+fastCells,
    interior:{months:interior.length,rank_digits:interiorRank.toString().length},
    large:{months:large.length,days:large.reduce((a,b)=>a+b,0),
      count_digits:fastLarge.count.toString().length}
  };
}

if(require.main===module){
  try{
    if(process.argv.length!==3)throw Error("expected --self-test or JSON path");
    if(process.argv[2]==="--self-test"){
      console.log(JSON.stringify(selfTest()));
    }else{
      const fs=require("node:fs"),path=process.argv[2];
      if(fs.statSync(path).size>1000000)throw Error("input too large");
      const input=JSON.parse(fs.readFileSync(path,"utf8"));
      const budget=input.maxCells===undefined?50000000:input.maxCells;
      if(!Number.isInteger(budget)||budget<1||budget>50000000)
        throw Error("invalid cell budget");
      const result=reverseRankOracle(input.lengths,input.word,1000000,budget);
      console.log(JSON.stringify({
        count:result.count.toString(),rank:result.rank.toString(),
        cells:result.cells,elapsed_ms:result.elapsedMs
      }));
    }
  }catch(e){console.error("ORACLE_ERROR "+e.message);process.exitCode=1;}
}
module.exports={reverseRankOracle};
