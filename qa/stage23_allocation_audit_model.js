// Stage23 QA-only allocation audit and independent bounded Mersenne-fold model.
// Run: node qa/stage23_allocation_audit_model.js
// Source lock 422874de123623dc262eecc80e3624fc9f02c281; review HEAD 1f9d17e0de9bdb07912828eb62d724f2e633d4b1.
// bigint.false blob 1e8de1147ba46cd0eb75a47f24673bbd9783946f;
// monster_bootstrap.false blob f3e51dabc3c4afc95ad75ea79c572f5024f75a38.
//
// STATIC COUNT: every framed op appends 22 saved cells and one return cell.
// op0(1) appends 3 digit-record cells, total 26. op6 doubling k -> k+1:
// 23 frame/return + n+1 scratch digits + m+2 result cells = 26+n+m.
// op18(127): 23 + 1 argument + 26 + 127*(2 argument cells + op6).
// op19: 23 + 1 arg + op18 + 1 arg + op0(1) + 2 args +
// op7(2^127,1): 23+15 scratch+17 result = 55. Total 5648.
// Each op25 calls op19 once with an extra argument, 5649 cells.
// Stage counts derive from op24 r=2..46 five SAVE sites; op29 seven rows
// with initial SAVE and seven iterations; op31 46 rows, five preliminary
// SAVE, one after predecessor sum, eleven iterations with five SAVE each;
// op37 six; op38 46 rows with exactly three position<4 and six final SAVE;
// op39 12 batches, one sum SAVE and six per-bowl SAVE.
// This quantifies only op25 constant construction, NOT full stage increments.
// All op19 intermediates are private to the SAVE except the returned M
// record when a positive input is a multiple. op15/16 append frames, scratch,
// quotient/remainder and argument cells; reclaiming blindly invalidates handles.
// op40 return graph: root [2,finalBowls,order46], finalBowls [6,6 bigint
// handles], order46 [6,6 scalars]. Preserve all cells below entry z;
// preserve caller frame registers, input records, freshness/disjointness of
// returned graph (even when numerical values equal). Never truncate z alone:
// physical FALSE stack and absolute picks must match. No public handle reuse.
// First candidate: replace repeated internal SAVE constant construction and
// generic division by Mersenne folding for canonical nonnegative operands,
// not global compaction. 127=14*9+1; split at limb 14 bit 1; add low+high.
// x>0 stays positive, and congruence mod M is invariant; terminate at <=M,
// which preserves M for positive multiples and 0 for zero. Intermediate
// addition max 1023, no 32-bit overflow. Domain model 1..32 limbs only;
// production bound of every call site still needs verification.
// QA model uses JS BigInt solely for independent input/oracle, not fold.
// Model PASS is not FALSE Native, differential of production, or Stage23.
// A future QA-only FALSE candidate must preserve all pre-entry cells and frame,
// assert fresh disjoint outputs and retained handles after two small calls;
// test 0,M-1,M,M+1,2M, M^2, max limbs, leading zero/invalid domain as applicable.
// Do not promote or run double-full until candidate Native and count budget
// established; unchanged limits 600s/2GiB. No Stage24/main/merge.
function fold512(input) {
  const trim=a=>{while(a.length>1 && a[a.length-1]===0)a.pop();return a;};
  let a=input.slice(), folds=0;
  if(a.length<1||a.length>32||a.some(x=>!Number.isInteger(x)||x<0||x>511)||(a.length>1&&a[a.length-1]===0))throw Error("domain");
  while(a.length>15||(a.length===15&&a[14]>1)){
    const low=a.slice(0,14).concat([(a[14]||0)%2]);
    const high=[];
    for(let i=14;i<a.length;i++)high.push(Math.floor(a[i]/2)+256*((a[i+1]||0)%2));
    let carry=0,out=[];
    for(let i=0;i<Math.max(low.length,high.length)||carry;i++){
      const t=(low[i]||0)+(high[i]||0)+carry;out.push(t%512);carry=Math.floor(t/512);
    }
    a=trim(out);folds++;if(folds>4)throw Error("fold bound");
  }
  return {digits:a,folds};
}
function run(){
 const M=(1n<<127n)-1n, limit=1n<<288n;
 const encode=x=>{const a=[];do{a.push(Number(x%512n));x/=512n;}while(x);return a;};
 const decode=a=>a.reduceRight((v,d)=>512n*v+BigInt(d),0n);
 let cases=0,maxFolds=0,seed=0x23f01234;
 const rng=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0;};
 const check=x=>{if(x<0n||x>=limit)return;const a=encode(x),before=a.join(","),r=fold512(a);const expected=x===0n?0n:1n+(x-1n)%M;if(decode(r.digits)!==expected||a.join(",")!==before||r.digits.some(v=>v<0||v>511)||r.digits.length>15||(r.digits.length>1&&r.digits.at(-1)===0))throw Error("mismatch "+x);cases++;maxFolds=Math.max(maxFolds,r.folds);};
 for(let k=0;k<=288;k++)for(const delta of [-1n,0n,1n])check((1n<<BigInt(k))+delta);
 for(const n of [0n,1n,2n,3n,M-1n,M,M+1n,(1n<<160n)-1n])for(const delta of [-1n,0n,1n])check(n*M+delta);
 for(let i=0;i<4096;i++){let x=0n;for(let j=0,n=1+rng()%32;j<n;j++)x=x*512n+BigInt(rng()%512);check(x);}
 const d=k=>Math.floor(k/9)+1;
 let double=0;for(let k=0;k<127;k++)double+=2+26+d(k)+d(k+1);
 const op18=23+1+26+double,op19=23+1+op18+1+26+2+23+15+17;
 const stages=[["op24",45*5],["op29",7*(1+7)],["op31",46*(5+1+11*5)],["op37",6],["op38",46*(3+6)],["op39",12*(1+6)]];
 const total=stages.reduce((s,[_,n])=>s+n,0);
 if(op19!==5648||total!==3591)throw Error("count");
 return {cases,maxFolds,op18,op19,stages:stages.map(([op,n])=>({op,n,cells:n*(op19+1)})),total,cells:total*(op19+1)};
}
console.log(JSON.stringify(run(),null,2));
