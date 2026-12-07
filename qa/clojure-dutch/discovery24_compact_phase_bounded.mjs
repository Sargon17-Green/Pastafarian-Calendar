// QA-only compact phase component. No full-call or production acceptance.
function compactPhase(p,rankText,target,P=4096,C=2048,limits={}){
  // QA component only. Logical arithmetic/represented DP writes; not all controls,
  // JSON/serialization, bitlength implementation, or exact-phase work are metered.
  const W=85722, capS=BigInt(limits.S??550000000000n),capT=BigInt(limits.T??65000000000000000000000n),capDP=BigInt(limits.DP??5000000),capL=BigInt(limits.L??1000000000);
  let S=0n,T=0n,DP=0n,L=0n,peakL=0n,maxCache=0,hits=0,misses=0,evictions=0;
  const m=p.length,s=[0];for(const k of p)s.push(s.at(-1)+k);
  if(!p.every(k=>Number.isSafeInteger(k)&&k>=2&&k<=123)||m>33||s.at(-1)>3569||target<1||target>Math.min(520,s.at(-1))||!Number.isInteger(P)||P<2||P>4096||!Number.isInteger(C)||C<1||C>2048||!/^[1-9][0-9]{0,5999}$/.test(rankText))throw Error("input");
  const width=x=>Math.max(1,(x<0n?-x:x).toString(2).length);
  function charge(ds,dt,dd=0n){for(const [metric,spent,delta,cap] of [["S",S,ds,capS],["T",T,dt,capT],["DP",DP,dd,capDP]])if(spent+delta>cap)throw Object.assign(Error("refusal"),{metric,spent:String(spent),next:String(delta),numeric_witness:null});S+=ds;T+=dt;DP+=dd;}
  function reserve(delta){if(L+delta>capL)throw Object.assign(Error("refusal"),{metric:"L",spent:String(L),next:String(delta),numeric_witness:null});L+=delta;if(L>peakL)peakL=L;if(L<0n)throw Error("inventory");}
  function op(k,x,y){const u=width(x),v=width(y),b=k==="mul"?u+v:k==="add"||k==="sub"?Math.max(u,v)+1:u;if(Math.max(u,v,b)>W)throw Error("W");charge(1n,BigInt(k==="mul"||k==="div"?u*v:Math.max(u,v)+1));return k==="mul"?x*y:k==="div"?x/y:k==="add"?x+y:k==="sub"?x-y:x<y?-1:x>y?1:0;}
  const add=(a,b)=>op("add",a,b),sub=(a,b)=>op("sub",a,b),mul=(a,b)=>op("mul",a,b),div=(a,b)=>op("div",a,b),cmp=(a,b)=>op("cmp",a,b);
  function shift(x,k){if(k<0||k>W)throw Error("shift");charge(1n,BigInt(width(x)+1));return x>>BigInt(k);}
  function ceil(x,k){if(!k)return x;let q=shift(x,k);charge(1n,BigInt(width(x)+1));let back=q<<BigInt(k);return cmp(back,x)===0?q:add(q,1n);}
  function norm(l,h,e){while(width(h)>P){const k=width(h)-P;l=shift(l,k);h=ceil(h,k);e+=k;}return [l,h,h===0n?0:e];}
  const val=x=>norm(x,x,0),one=val(1n),zero=val(0n);
  function align(a,e){return [shift(a[0],e-a[2]),ceil(a[1],e-a[2])];}
  function plus(a,b){let e=Math.max(a[2],b[2]),[l,h]=align(a,e),[x,y]=align(b,e);return norm(add(l,x),add(h,y),e);}
  function times(a,b){return norm(mul(a[0],b[0]),mul(a[1],b[1]),a[2]+b[2]);}
  function minus(a,b){let e=Math.max(a[2],b[2]),[l,h]=align(a,e),[x,y]=align(b,e);let lo=sub(l,y),hi=sub(h,x);return norm(cmp(lo,0n)<0?0n:lo,cmp(hi,0n)<0?0n:hi,e);}
  function scaled(x,e,y,f){if(!x||!y)return cmp(x,y);const u=width(x)+e,v=width(y)+f;if(u!==v)return u<v?-1:1;if(e<f)return -scaled(y,f,x,e);let q=shift(y,e-f),c=cmp(x,q);if(c)return c;charge(1n,BigInt(width(y)+1));return cmp(q<<BigInt(e-f),y)===0?0:-1;}
  function greater(a,b){return scaled(a[0],a[2],b[1],b[2])>0;}
  function le(a,b){return scaled(a[1],a[2],b[0],b[2])<=0;}
  function query(rest,o,c){if(c===m)return [m,0,[]];let n=rest[c],f=[];if(o===c)return [c+1,n-1,[]];for(let i=c+1;i<o;i++){n+=rest[i];f.push([n-1,rest[i]-1]);}return [o,n,f];}
  const shared=BigInt(4*65536*8+8*6000*4+64*(4*m+target+256)+128*W),chkBits=BigInt(3*(4*P+64*(m+16))),rowSlot=BigInt(2*P+128),cacheSlot=BigInt(2*P+256);
  reserve(shared+chkBits);
  const rows=new Map(),cache=new Map();let child=null,rowCount=0;
  for(let i=m-1;i>=1;i--){let k=p[i],w=1n,acc=zero,row=[];for(let t=0;t<=s[i];t++){if(t)w=div(mul(w,BigInt(t+k-2)),BigInt(t));acc=plus(acc,times(val(w),child?child[t+k-1]:one));reserve(rowSlot);charge(0n,0n,1n);row.push(acc);rowCount++;}charge(0n,0n,1n);rows.set(i,row);child=row;}
  function choose(n,k){k=Math.min(k,n-k);let key=n+","+k;if(cache.has(key)){hits++;let v=cache.get(key);charge(0n,0n,2n);cache.delete(key);cache.set(key,v);return v;}misses++;let w=1n;for(let j=1;j<=k;j++)w=div(mul(w,BigInt(n-j+1)),BigInt(j));let v=val(w);if(cache.size===C){charge(0n,0n,1n);cache.delete(cache.keys().next().value);reserve(-cacheSlot);evictions++;}reserve(cacheSlot);charge(0n,0n,1n);cache.set(key,v);maxCache=Math.max(maxCache,cache.size);return v;}
  function get(q){let [i,t,fs]=q,v=i===m?one:rows.get(i)[t];if(!v)throw Error("query");for(let [n,k] of fs)v=times(v,choose(n,k));return v;}
  const root=get(query(p,0,0));let r=zero;for(const ch of rankText)r=plus(times(r,val(10n)),val(BigInt(ch)));
  if(greater(r,root)||!le(r,root))throw Error("root interval ambiguous");
  const rest=p.slice(),prefix=[1],checks={};rest[0]--;let o=1,c=0,legacy=0,first=null,skips=0;
  function snap(){charge(0n,0n,1n);checks[prefix.length]={rest:rest.slice(),o,c,rank_i:r,suffix_i:get(query(rest,o,c)),legacy,skips};}
  if(target===1)snap();
  while(prefix.length<target){let n=rest.reduce((x,y)=>x+y,0),active=false,found=false;for(let i=0;i<Math.min(m,o+1);i++){if(!rest[i]||(rest[i]===1&&i!==c))continue;let cost=0;if(i<o&&!active){cost=1+(m-o)*n;active=true;}if(i===o)cost=1+(m-o-1)*n;if(cost){if(!first&&legacy+cost>5000000)first=[prefix.length+1,legacy,legacy+cost];legacy+=cost;}let nxt=rest.slice();nxt[i]--;let no=Math.max(o,i+1),nc=c+Number(rest[i]===1),b=get(query(nxt,no,nc));if(greater(r,b)){r=minus(r,b);skips++;continue;}if(le(r,b)){charge(0n,0n,2n);rest[i]--;o=no;c=nc;prefix.push(i+1);found=true;break;}throw Error("ambiguous prefix "+(prefix.length+1));}if(!found)throw Error("no block");if([81,82,520,target].includes(prefix.length))snap();}
  // Only immutable checkpoint state and prefix leave the phase. No raw skipped queries.
  const lastSize=cache.size;charge(0n,0n,BigInt(rows.size+cache.size));rows.clear();cache.clear();child=null;reserve(-BigInt(rowCount)*rowSlot-BigInt(lastSize)*cacheSlot);
  if(L!==shared+chkBits||rows.size||cache.size)throw Error("phase release");
  return {prefix,checks,root,first,skips,numeric_witness:null,metrics:{S:String(S),T:String(T),DP:String(DP),peakL:String(peakL),handoffL:String(L),rowCount,maxCache,hits,misses,evictions,rowsAfter:rows.size,cacheAfter:cache.size},scope:"COMPACT_COMPONENT_ONLY"};
}
export {compactPhase};
