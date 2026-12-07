// QA design certificate only; node discovery24_phase_certificate.mjs
// Source contract: src/pastafari/alternatieve_prefix.clj blob cfa11a3a1144cdcbc7b001b1a2c99bda02558c21.
// Canonical profile from run 47535165384 / job 145720842719, source f7bdac4b655942e05a240c2f3277403f0862e675.
// Not a certificate for the current full-call prototype. Conditions must be implemented:
// bounded LRU 2048, compact rows/cache released before exact phase; retain only prefix/checkpoints,
// not raw skipped queries. No dense or forward oracle in admitted call (separate QA).
// L is logical payload, not RSS or JVM heap. Bounds cover only declared buffer/slot inventory.
// R_i(t) <= C(t+k-1,k-1)*R_(i+1)(t+k-1) by hockey-stick and monotonicity;
// iterate this at t=sum(profile[:i]) to bound each reverse row.
// Primitive S: one per arithmetic or control. T: max(1,bitlength(a))*max(1,bitlength(b))
// for mul/div/mod; max(widths)+1 for add/sub/compare; controls 64 bits.
// Charge logical div and mod separately, sticky shift/popcount/compare separately (each <= W+1
// bit work; a composite must expand), conversion as digit/byte loops, no unmetered math.comb.
// Each primitive checks W and S/T before work; precharge DP before every represented mutation;
// quotas are enforced limits, NOT a proof the implementation terminates within them.
// All phase checks are certificate preflight only; no exact canonical execution or admission claim.
function phaseCertificate(){
  const p=[103,119,108,107,112,95,116,113,117,70,85,120,111,122,110,75,116,107,121,122,100,93,119,106,80,114,123,117,113,114,117,102,122];
  const m=p.length,n=p.reduce((a,b)=>a+b,0),target=520,cut=20,P=4096,C=2048,chk=3;
  const s=[0];for(const k of p)s.push(s.at(-1)+k);
  const B=2*n*6+2*12+8,W=2*B+2,U=n*6+1;
  function choose(a,b){let z=1n;for(let j=1;j<=b;j++)z=z*BigInt(a-b+j)/BigInt(j);return z;}
  const width=x=>x.toString(2).length;
  const sum=(from,to,fn)=>{let v=0;for(let i=from;i<=to;i++)v+=fn(i);return v;};
  const compactCells=sum(1,m-1,i=>s[i]+1);
  const reverseCells=sum(cut,m-1,i=>s[i]+1);
  const adjCells=sum(1,cut,i=>s[i]+1);
  const reverseBits=sum(cut,m-1,i=>{let t=s[i],z=1n;for(let j=i;j<m;j++){z*=choose(t+p[j]-1,p[j]-1);t+=p[j]-1;}return (s[i]+1)*width(z);});
  const Q=1+(target-1)*m+chk, factors=Q*m, K=122;
  // Contract reserves logical payload: fixed input buffers, decimal material,
  // bounded serialized output, metadata, and 128 W-bit temporary slots.
  // Caller must enforce the named buffer/slot ceilings and release phase-local data.
  const shared=4*65536*8+8*6000*4+64*(4*m+target+256)+128*W;
  const checkpointBits=chk*(4*P+64*(m+16));
  const compact=shared+checkpointBits+compactCells*(2*P+64+64)+C*(2*P+64*4);
  // Conservative even if all injection vectors exist at once; additional two
  // maximum-sized vectors cover transition overlap. All coefficient histories
  // must extend injectively to legal complete words, hence <= m^n.
  const exact=shared+checkpointBits+reverseBits+64*reverseCells+
    (adjCells+2*(s[cut]+1))*(U+64)+C*(12*K+64*3)+
    (target+chk)*(U+64*5)+2*(chk+1)*U;
  const L=Math.max(compact,exact);
  // These are enforced phase quotas, not measured or proven execution costs.
  // Every operation must be charged before work; exhausting any quota refuses.
  const quotas={parse:64*2*65536+128*6000,
    compact:256*compactCells+256*Q+factors*(256+64*(K+1)),
    exact:256*reverseCells+256*(1+2*chk)*adjCells+256*target*m+64*(K+1)*(C+target*m),
    output:128*65536};
  const S=Object.values(quotas).reduce((a,b)=>a+b,0);
  const T=BigInt(S)*BigInt(W+1)**2n;
  // Deliberately overcount zero initialization, row updates, cache replacement,
  // query/checkpoint insertion and per-evaluation injection vectors.
  const DP=2*compactCells+2*reverseCells+3*(1+2*chk)*adjCells+factors+
    (C+target*m)+4*(target+chk);
  const caps={S:550000000000n,T:65000000000000000000000n,L:1000000000n,DP:5000000n};
  const required={S:BigInt(S),T,L:BigInt(L),DP:BigInt(DP)};
  function admit(limits){for(const k of Object.keys(required)){if(typeof limits[k]!=="bigint"||limits[k]<0n||required[k]>limits[k])return {status:"REFUSED",metric:k,numeric_witness:null};}return {status:"CERTIFICATE_PREFLIGHT_ONLY",numeric_witness:null};}
  const ensure=(v,msg)=>{if(!v)throw Error(msg);};
  ensure(n===3569&&m===33&&compactCells===56502&&reverseCells===36208&&adjCells===22444,"profile");
  ensure(reverseBits===160706024,"reverse bound");
  ensure(admit(caps).status==="CERTIFICATE_PREFLIGHT_ONLY","approved ceilings");
  ensure(admit(required).status==="CERTIFICATE_PREFLIGHT_ONLY","exact cap");
  const checks={};for(const k of Object.keys(required)){let r=admit({...required,[k]:required[k]-1n});ensure(r.status==="REFUSED"&&r.metric===k&&r.numeric_witness===null,"one-under "+k);checks[k]=r;}
  ensure(compact+exact>1000000000&&L<1000000000,"phase separation");
  return {project:"PC-BRANCH-CLOJURE-DUTCH",source:"486f2901506e57e8d91ee5394a06d82ce8338738",profile:p,m,n,target,cut,W,U,compactCells,reverseCells,adjCells,reverseBits,shared,checkpointBits,compact,exact,L,quotas,required,caps,checks,legacy:5000000,stage2_accepted:false,production_admission:false,execution_metered:false};
}
const result=phaseCertificate();
console.log(JSON.stringify(result,(_,v)=>typeof v==="bigint"?v.toString():v,2));
