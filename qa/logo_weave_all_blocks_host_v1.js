'use strict';
// PC-BRANCH-LOGO-IDO | Nur host-QA, ne produkta kodo.
// La retrograda DP donas la distribuo di la poziciono dil unesma fermo.
// La antaŭa pezo F(t) dependas nur de la prefixo e de la fermo-poziciono t.
// Por omna legala etiketo, decremento chanjas nur un transformo; la cetera prefixo e sufixo esas komuna.
// La nova etiketo (se ol ne ja apertis) esas apertita pos la selekto.
// Memoro: konservas prefix-pezi nur por la legala etiketi; liberigas oli dum la retrograda trairo.
// Ca kandidato ne pruvos Native-tempo o 2GiB VA; nula hardkodita rezulto.
function choices(r,o){const c=r.findIndex(x=>x>0);return r.map((x,j)=>j).filter(j=>r[j]>0&&j<=o&&(r[j]>1||j===c));}

function sum(a){return a.reduce((x,y)=>x+y,0n);}

function stepSuffix(a,S,r,fresh){
  if(S===0){const b=Array(r+1).fill(0n);b[r]=1n;return b;}
  const tails=Array(S+2).fill(0n);
  for(let t=S;t>=1;t--)tails[t]=tails[t+1]+a[t];
  const b=Array(S+r+1).fill(0n);
  if(fresh&&r===1){b[1]=tails[1];return b;}
  let bin=1n;const d=fresh?2:1;
  for(let q=1;q<=S;q++){b[r+q-1]=bin*tails[q];if(q<S)bin=bin*BigInt(r+q-d)/BigInt(q);}
  return b;
}

function stepPrefix(f,S,r,fresh){
  const n=S-r,b=Array(n+1).fill(0n);
  if(fresh&&r===1){for(let t=1;t<=n;t++)b[t]=f[1];return b;}
  let bin=1n,acc=0n;const d=fresh?2:1;
  for(let t=1;t<=n;t++){acc+=bin*f[r+t-1];b[t]=acc;if(t<n)bin=bin*BigInt(r+t-d)/BigInt(t);}
  return b;
}

function allBlocks(r,o){
  if(!Array.isArray(r)||!Number.isInteger(o)||o<0||o>r.length||r.some(x=>!Number.isInteger(x)||x<0))throw Error('stato ne valida');
  const c=r.findIndex(x=>x>0);
  if(c<0)return {total:1n,blocks:[]};
  if(c>o||r.slice(c).some(x=>x===0))throw Error('prefixo ne valida');
  const cs=choices(r,o),wanted=new Set(cs),prefix=new Map();
  let S=r.reduce((a,b)=>a+b,0),f=Array(S+1).fill(1n);
  for(let j=c;j<=cs[cs.length-1];j++){
    if(wanted.has(j))prefix.set(j,f);
    if(j<cs[cs.length-1]){f=stepPrefix(f,S,r[j],j>=o);S-=r[j];}
  }
  let a=[0n],T=0;const blocks=[];
  for(let j=r.length-1;j>=c;j--){
    if(wanted.has(j)){
      const m=r[j]-1,weights=prefix.get(j);
      let n;
      if(m===0){if(j!==c)throw Error('nelegala fermo');n=T===0?1n:sum(a);}
      else if(T===0)n=weights[m];
      else {let tail=sum(a),bin=1n;n=0n;
        for(let q=1;q<=T;q++){n+=weights[m+q-1]*bin*tail;tail-=a[q];if(q<T)bin=bin*BigInt(m+q-1)/BigInt(q);}
      }
      blocks.push({j,n});prefix.delete(j);
    }
    a=stepSuffix(a,T,r[j],j>=o);T+=r[j];
  }
  blocks.reverse();const total=sum(a);
  if(sum(blocks.map(x=>x.n))!==total)throw Error('partiso ne konkordas');
  return {total,blocks};
}

function literalTest(){
  let vectors=0,states=0,blocks=0;
  function check(v){const memo=new Map();
    function visit(r,o){const key=r.join(',')+':'+o;if(memo.has(key))return memo.get(key);
      const c=r.findIndex(x=>x>0),expected=[];
      if(c>=0){for(let j=0;j<r.length;j++){if(r[j]===0||j>o||(r[j]===1&&j!==c))continue;const a=r.slice();a[j]--;expected.push({j,n:visit(a,Math.max(o,j+1))});}}
      const n=c<0?1n:sum(expected.map(x=>x.n)),got=allBlocks(r,o);
      if(got.total!==n||got.blocks.length!==expected.length||got.blocks.some((x,i)=>x.j!==expected[i].j||x.n!==expected[i].n))throw Error(key);
      memo.set(key,n);states++;blocks+=expected.length;return n;
    }
    visit(v,0);vectors++;
  }
  function gen(v,k){if(!k){check(v);return;}for(let x=1;x<=4;x++)gen([...v,x],k-1);}
  for(let k=1;k<=4;k++)gen([],k);
  return {vectors,states,blocks};
}

if(require.main===module)console.log(JSON.stringify(literalTest()));
module.exports={allBlocks,literalTest};
