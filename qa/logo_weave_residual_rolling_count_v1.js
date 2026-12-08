'use strict';
// QA-only residual count; labels are 0-based in this host model.
// opened is number of labels already opened. Zero residuals are a closed prefix.
// D_i[k] counts suffix words whose earliest label closes at position k.
// Insert r copies of label i before the earliest closure of the old word.
// With q=k-r old symbols before its final copy, require old closure t>q.
// For unopened labels force first copy at position 1; opened labels need no first constraint.
// Two DP rows and one suffix-sum row only; no claim of native performance.
function countResidual(rem,opened){
  if(!Array.isArray(rem)||!Number.isInteger(opened)||opened<0||opened>rem.length||rem.some(x=>!Number.isInteger(x)||x<0))throw Error("bad state");
  let closed=0; while(closed<rem.length&&rem[closed]===0)closed++;
  if(closed>opened||rem.slice(closed).some(x=>x===0))throw Error("non-prefix closed labels");
  let dp=[0n,1n], S=0;
  for(let i=rem.length-1;i>=closed;i--){
    const r=rem[i], fresh=i>=opened;
    if(S===0){dp=Array(r+1).fill(0n);dp[r]=1n;S=r;continue;}
    const tails=Array(S+2).fill(0n);for(let t=S;t>=1;t--)tails[t]=tails[t+1]+dp[t];
    const next=Array(S+r+1).fill(0n);
    if(fresh&&r===1)next[1]=tails[1];
    else {
      const d=fresh?2:1; let bin=1n;
      for(let k=r;k<=S+r-1;k++){
        next[k]=bin*tails[k-r+1];
        bin=bin*BigInt(k-d+1)/BigInt(k-r+1);
      }
    }
    dp=next;S+=r;
  }
  return S===0?1n:dp.reduce((a,b)=>a+b,0n);
}
function legal(rem,opened,j){const closed=rem.findIndex(x=>x!==0);return rem[j]>0&&j<=opened&&(rem[j]!==1||j===closed);}
function exhaustive(lengths){
  let states=0;const memo=new Map();
  function visit(rem,opened){
    const key=rem.join(",")+":"+opened;if(memo.has(key))return memo.get(key);
    let total=0n;if(rem.every(x=>x===0))total=1n;
    else for(let j=0;j<rem.length;j++)if(legal(rem,opened,j)){
      const n=rem.slice();n[j]--;total+=visit(n,Math.max(opened,j+1));
    }
    const actual=countResidual(rem,opened);if(actual!==total)throw Error(key+" expected "+total+" got "+actual);
    states++;memo.set(key,total);return total;
  }
  visit(lengths,0);return states;
}
function selftest(){let states=0,vectors=0;function gen(v,k){if(k===0){states+=exhaustive(v);vectors++;return;}for(let r=1;r<=4;r++)gen([...v,r],k-1);}for(let k=1;k<=4;k++)gen([],k);return {vectors,states};}
if(require.main===module){console.log(JSON.stringify(selftest())); const v=process.argv.slice(2).map(Number); if(v.length) console.log(countResidual(v,0).toString());}
module.exports={countResidual,selftest};
