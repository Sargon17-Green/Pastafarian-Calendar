// INT02: independent algebraic QA; not a native COBOL test.
// Enumerate small residual states directly, compare the exact sequential
// binomial ratio against a fresh product. An opening multiplies A by
// C(S+n-2,n-2), identical to the future-row difference coefficient.
function C(n,k){if(k<0||k>n)return 0n;let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-i+1)/BigInt(i);return z;}
function A(r,c,o){let p=0,z=1n;for(let i=c;i<o;i++){p+=r[i];z*=C(p-1,r[i]-1)}return z}
let states=0,edges=0,ratios=0,opens=0;
for(let m=1;m<=5;m++){let l=Array(m).fill(4);const seen=new Set();function walk(r,c,o){let key=[c,o,...r].join();if(seen.has(key))return;seen.add(key);states++;let a=A(r,c,o),S=r.slice(c,o).reduce((x,y)=>x+y,0);for(let i=c;i<=o&&i<m;i++){if(i<o&&r[i]===1&&i!==c)continue;let rr=r.slice();rr[i]--;let cc=c,oo=o;if(i===o)oo++;else if(rr[i]===0)cc++;let b=a,p=0;if(i===o){b*=C(S+l[i]-2,l[i]-2);opens++}else{for(let j=c;j<o;j++){p+=r[j];if(j<i||(j===i&&r[j]===1))continue;let num=j===i?r[j]-1:p-r[j],den=p-1;let t=b*BigInt(num);if(t%BigInt(den))throw Error("nonexact");b=t/BigInt(den);ratios++}}if(b!==A(rr,cc,oo))throw Error("factor mismatch");edges++;walk(rr,cc,oo)}}walk(l.slice(),0,0)}
console.log(JSON.stringify({states,edges,ratios,opens,verdict:"EXACT_FACTOR_UPDATE_MODEL_ONLY"}));
