// QA: onafhankelijke scalaire controle; geen toelating voor productie.
function scalarControle(p,rang,x){
 const eis=(b,m)=>{if(!b)throw Error(m)},m=p.length,cache=new Map();let vragen=0;
 function kies(n,k){let v=1n;k=Math.min(k,n-k);for(let j=1;j<=k;j++)v=v*BigInt(n-j+1)/BigInt(j);return v}
 // Onafhankelijke voorwaartse invoeghistogrammen per scalaire vraag.
 // Geen omgekeerde DP-tabel, intervalrekenkunde of adjoint-samentrekking.
 function invoegen(i,t){const key=i+","+t;if(cache.has(key))return cache.get(key);let hist=[1n],n=t;for(let j=i;j<m;j++){const k=p[j],volg=[0n];let som=0n,w=kies(n+k-2,k-2);for(let gap=0;gap<=n;gap++){if(gap<hist.length)som+=hist[gap];volg.push(som*w);if(gap<n)w=w*BigInt(n-gap)/BigInt(n-gap+k-2)}hist=volg;n+=k}const z=hist.reduce((a,b)=>a+b,0n);cache.set(key,z);return z}
 function aantal(rest,o,c){vragen++;if(c===m)return 1n;if(c===o)return invoegen(c+1,rest[c]-1);let n=rest[c],b=1n;for(let j=c+1;j<o;j++){n+=rest[j];b*=kies(n-1,rest[j]-1)}return b*invoegen(o,n)}
 const wortel=aantal(p,0,0);eis(wortel===x.root,"wortel");let rest=p.slice(),o=0,c=0,r=BigInt(rang),blokken=0,controlepunten=0;
 for(let pos=1;pos<=x.prefix.length;pos++){const j=x.prefix[pos-1]-1;for(let i=c;i<j;i++){if(!rest[i]||(rest[i]===1&&i!==c))continue;const nxt=rest.slice();nxt[i]--;r-=aantal(nxt,Math.max(o,i+1),c+Number(rest[i]===1));blokken++}eis(j>=c&&j<=o&&j<m&&rest[j]>0&&!(rest[j]===1&&j!==c),"letter");if(rest[j]===1)c++;rest[j]--;o=Math.max(o,j+1);if(x.checkpoints[pos]){const suffix=aantal(rest,o,c),q=x.checkpoints[pos];eis(r===q.rank&&suffix===q.suffix&&r>=1n&&r<=suffix,"controlepunt "+pos);controlepunten++}}
 return {vragen,uniekeVragen:cache.size,blokken,controlepunten};
}
export {scalarControle};
