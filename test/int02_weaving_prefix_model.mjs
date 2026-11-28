// INT02 independent direct state recursion vs in-place prefix recurrence.
// Small cases intentionally exercise mathematical kernel outside year domain.
// This test never invokes COBOL and makes no Native claim.
function prefixCount(l) {
  let b=l.reduce((s,n)=>s+n-1,0), v=Array(b+1).fill(1n);
  for(let k=l.length-1;k>=0;k--){
    let n=l[k], lim=b-(n-1), c=1n, p=0n;
    for(let s=0;s<=lim;s++){
      if(s){let q=c*BigInt(n+s-2); if(q%BigInt(s))throw Error("nonexact"); c=q/BigInt(s);}
      p+=c*v[n-1+s]; v[s]=p;
    }
    v.length=lim+1;b=lim;
  }
  return v[0];
}
function brute(l){
  let memo=new Map();
  function rec(r,o,c){
    let key=r.join(",")+"|"+o+"|"+c;
    if(memo.has(key))return memo.get(key);
    if(c===l.length)return 1n;
    let t=0n;
    for(let i=c;i<=Math.min(o,l.length-1);i++){
      if(i===o){let q=r.slice();q[i]--;t+=rec(q,o+1,c);}
      else if(r[i]>1||i===c){let q=r.slice();q[i]--;t+=rec(q,o,c+(q[i]===0?1:0));}
    }
    memo.set(key,t);return t;
  }
  return rec(l,0,0);
}
let checked=0;
for(let m=1;m<=4;m++){
  let l=Array(m).fill(4);
  function run(i){
    if(i===m){if(prefixCount(l)!==brute(l))throw Error(l.join(","));checked++;return;}
    for(let n=4;n<=6;n++){l[i]=n;run(i+1);}
  }
  run(0);
}
const example=prefixCount([123,123,6]).toString();
if(example!=="10833957994079260705755737601438586150242245131059118829223333146120866657711848624") throw Error("stress regression");
console.log(JSON.stringify({checked,example,verdict:"ORACLE_ONLY_NOT_NATIVE"}));
