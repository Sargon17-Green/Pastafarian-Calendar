'use strict';
// PC-BRANCH-LOGO-IDO. Izolita kontrolo di la kombinita trairo v2.
// Nula konocata vorto, rango di oraklo o loko di transiro en la
// desrango. La retro-rango ricevas nur la efektiva rezulto di Logo.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {setupOracle}=require('./logo_weave_tail_oracle_v1.js');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const [mode,kind,dir]=process.argv.slice(2);
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const read=p=>fs.readFileSync(p,'utf8');
function exact(p,h){let s=read(p);assert.equal(sha(s),h,p);return s;}
function replace(s,a,b){assert.equal(s.split(a).length,2,a);const t=s.replace(a,b);assert.equal(t.replace(b,a),s);return t;}
function host(){
  const bin=(s,m)=>{if(m===1)return s===0?1n:0n;let x=1n;for(let i=1;i<=m-2;i++)x=x*BigInt(s+i)/BigInt(i);return x;};
  let vectors=0,states=0,edges=0,skipped=0,zeroBlocks=0;
  function check(v){
    vectors++;const k=v.length,memo=new Map(),seen=new Set(),gm=new Map();
    const count=(r,o)=>{const key=r.join()+':'+o;if(memo.has(key))return memo.get(key);const c=r.findIndex(Boolean);if(c<0)return 1n;let n=0n;for(let j=c;j<Math.min(o+1,k);j++)if(r[j]&&(j===c||r[j]>1)){const a=r.slice();a[j]--;n+=count(a,Math.max(o,j+1));}memo.set(key,n);return n;};
    const g=(i,s)=>{if(i===k)return 1n;if(s<0)return 0n;const key=i+':'+s;if(gm.has(key))return gm.get(key);let z=0n;for(let t=0;t<=s;t++)z+=bin(t,v[i])*g(i+1,t+v[i]-1);gm.set(key,z);return z;};
    let s=0,G=[],C=[];for(let i=0;i<k;i++){G.push(g(i,s));C.push(bin(s,v[i]));s+=v[i]-1;}G.push(1n);
    function walk(r,o,w,s,G,C,n){
      const key=r.join()+':'+o;if(seen.has(key))return;seen.add(key);states++;
      assert.equal(count(r,o),n);
      let t=s;for(let h=o;h<k;h++){assert.equal(C[h],bin(t,v[h]));if(h>o)assert.equal(G[h-o],g(h,t));t+=v[h]-1;}
      const c=r.findIndex(Boolean);if(c<0)return;
      let nw=0n,nn=0n;if(o<k){nw=w*C[o];nn=nw*G[1];}
      let z=n-nn,ww=w,ts=s;
      for(let j=o-1;j>=c;j--){
        if(r[j]===1&&j!==c){zeroBlocks++;ts--;continue;}
        const pn=j===c?0n:z*BigInt(ts-r[j])/BigInt(ts-1);
        const pw=j===c?0n:ww*BigInt(ts-r[j])/BigInt(ts-1);
        const a=r.slice();a[j]--;const n1=z-pn,w1=ww-pw;
        assert.equal(n1,count(a,o));edges++;
        let G1=G.slice(),C1=C.slice();
        if(o<k){let t=s;for(let h=o;h<k;h++){const m=v[h],b=C[h];
          if(h===o){G1[0]=0n;skipped++;}else G1[h-o]=G[h-o]-b*G[h-o+1];
          C1[h]=m===1?(t===1?1n:0n):b*BigInt(t)/BigInt(t+m-2);t+=m-1;}}
        walk(a,o,w1,s-1,G1,C1,n1);z=pn;ww=pw;ts-=r[j];
      }
      if(o<k&&nn>0n){const a=r.slice();a[o]--;assert.equal(nn,count(a,o+1));edges++;walk(a,o+1,nw,s+v[o]-1,G.slice(1),C,nn);}
    }
    walk(v,0,1n,0,G,C,count(v,0));
  }
  function gen(p,k){if(!k){check(p);return;}for(let m=1;m<=4;m++)gen(p.concat(m),k-1);}
  for(let k=1;k<=4;k++)gen([],k);
  assert.deepEqual([vectors,states,edges,skipped,zeroBlocks],[340,8762,15982,5040,4914]);
  console.log(JSON.stringify({vectors,states,edges,skipped,zeroBlocks}));console.log('FI_HOST_PASIS');
}
if(mode==='host'){host();process.exit(0);}
assert(['preti','kontrolo'].includes(mode)&&['mikra','piloto'].includes(kind));
assert(/^[a-zA-Z0-9_-]+$/.test(dir));
const list=a=>'['+a.join(' ')+']';
function digits(n){assert(n>0n);const a=[];while(n){a.push(n%10000n);n/=10000n;}return '1 '+list(a);}
const bi=n=>'['+digits(n)+']';
const parse=s=>s.split(' ').reduceRight((x,y)=>x*10000n+BigInt(y),0n);
const integrated='load "qa/logo_weave_integrated_v2.logo\n';
let src='',want='',v,q,G,lim;
if(kind==='mikra'){
  src=exact('join/walk.logo','6f85d9343442e43e7a5b20bdab962a72ffe3f646c30e4ac6c8dfbff636d21c8b');
  // La du libri esas kombinita; la originala test-programo restas.
  src=replace(src,'load "qa/logo_weave_join_v1.logo\n',integrated);
  const old='load "qa/logo_weave_open_tail_v1.logo\n';
  assert.equal(src.split(old).length,2);src=src.replace(old,'');
  want=exact('join/walk.log','8dcdb6ef7e11f094e1831410f170743b36cd02446003b0985c9420d662bf0cb4');
  exact('proof/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
}else{
  execFileSync('sha256sum',['-c','manifest.sha256'],{cwd:'wf',stdio:'pipe'});
  assert.equal(read('wf/source-sha.txt').trim(),'d28103950be0809f86792ac334214163a9163563');
  assert.equal(read('wf/native-exit.txt').trim(),'0');
  const diag=exact('wf/diagnostic.log','be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
  const corners=JSON.parse(exact('wf/corners.json','ae89665a12055532367dd2ad758b452fde827d0bf561f42fffdd362fe0bcf716'));
  v=diag.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number);
  q=parse(diag.match(/^WX_ASK_RANK 1 \[([0-9 ]+)\]$/m)[1]);
  G=corners.G.map(BigInt);assert.deepEqual(v,corners.v);assert.equal(G.length,v.length+1);
  assert.equal(G.at(-1),1n);assert.equal(G[0],parse(diag.match(/^WX_ASK_TOTAL 1 \[([0-9 ]+)\]$/m)[1]));
  assert.equal(v.reduce((a,b)=>a+b,0),4244);
  lim=320; // Nur limito dil piloto, ne loko di transiro.
  src='load "proof/bi-optimized.logo\nload "qa/logo_weave_factor_walk_v1.logo\nload "qa/logo_weave_factor_pack_v3.logo\n'+integrated;
  src+='make "v '+list(v)+'\nmake "q '+bi(q)+'\nmake "gs []\n';
  for(const g of G.slice().reverse())src+='make "gs fput '+bi(g)+' :gs\n';
  src+='make "lim '+lim+'\n';
  src+= 'print [FI_KOMENCO]\nmake "out qa.fj.walk :v :gs :q "true :lim\nprint [FI_DIREKTA_FIN]\nprint (sentence [FI_V] (first :out))\nprint (sentence [FI_Q] (item 2 :out))\nprint (sentence [FI_N] (last :out))\nmake "back qa.fj.walk :v :gs (first :out) "false :lim\nprint [FI_INVERSA_FIN]\nprint (sentence [FI_RETRO] (first :back))\nprint (sentence [FI_LO] (item 2 :back))\nprint (sentence [FI_GRANDESO] (last :back))\nprint [FI_FIN]\nbye\n';
}
if(mode==='preti'){fs.writeFileSync(dir+'/walk.logo',src,{flag:'wx'});process.exit(0);}
assert.equal(read(dir+'/walk.logo'),src);
const m=JSON.parse(read(dir+'/walk.json'));
assert(m.code===0&&m.wall>0&&m.wall<=(kind==='mikra'?180:2400)&&m.cpu>0&&m.rss>0&&m.rss<2097152&&m.va===2147483648);
let details={};
if(kind==='piloto'){
  const count=setupOracle(v),r=v.slice(),word=[];let o=0,n=G[0],left=q,lo=1n,blocks=0,transition=0;
  assert.equal(n,countResidual(r,0));
  for(let i=0;i<lim;i++){
    const c=r.findIndex(Boolean);let sum=0n,chosen=-1,b=0n;
    for(let j=c;j<=o&&j<r.length;j++)if(r[j]&&(j===c||r[j]>1)){
      const a=r.slice();a[j]--;const x=count(a,Math.max(o,j+1));sum+=x;blocks++;
      if(chosen<0){if(left<=x){chosen=j;b=x;}else{left-=x;lo+=x;}}
    }
    assert.equal(n,sum);assert(chosen>=0&&left>0n&&left<=b);word.push(chosen+1);r[chosen]--;o=Math.max(o,chosen+1);if(o===v.length&&!transition)transition=i+1;n=b;
  }
  assert(transition>0&&transition<lim);assert.equal(q,lo+left-1n);assert.equal(n,countResidual(r,o));
  want=['FI_KOMENCO','FI_DIREKTA_FIN','FI_V '+word.join(' '),'FI_Q '+digits(left),'FI_N '+digits(n),'FI_INVERSA_FIN','FI_RETRO '+word.join(' '),'FI_LO '+digits(lo),'FI_GRANDESO '+digits(n),'FI_FIN',''].join('\n');
  details={positions:lim,transition,blocks,word:sha(word.join(',')),rank:sha(String(q)),residual:sha(String(left)),lower:sha(String(lo)),size:sha(String(n))};
}
assert.equal(read(dir+'/walk.log'),want);
console.log(JSON.stringify({kind,...details,metrics:m,driver:sha(src),log:sha(want)}));
console.log(kind==='mikra'?'FI_MIKRA_PASIS':'FI_PILOTO_PASIS');
