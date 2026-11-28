// Independent model; not a COBOL execution or native gate.
function assert(x,msg){if(!x)throw Error(msg);}
function choose(n,k){if(k<0||k>n)return 0n;k=Math.min(k,n-k);let x=1n;for(let i=1;i<=k;i++)x=x*BigInt(n-k+i)/BigInt(i);return x;}
function initial(l){return {o:0,c:0,r:l.slice()};}
function children(l,s){let a=[];for(let i=s.c;i<Math.min(l.length,s.o+1);i++){
  if(i<s.o&&s.r[i]===1&&i!==s.c)continue;
  let t={o:s.o,c:s.c,r:s.r.slice()};t.r[i]--;if(i===s.o)t.o++;else if(t.r[i]===0)t.c++;
  a.push([i,t]);
}return a;}
function active(s){let p=0,a=1n;for(let i=s.c;i<s.o;i++){p+=s.r[i];a*=choose(p-1,s.r[i]-1);}return [p,a];}
function oracle(l){let mem=new Map();return function rec(s){let key=[s.o,s.c,...s.r].join(",");if(mem.has(key))return mem.get(key);let z=s.c===l.length?1n:children(l,s).reduce((a,[,t])=>a+rec(t),0n);mem.set(key,z);return z;};}
// Build a single future row on opening; no previous row retained.
// Source entries sit strictly above the destination in each in-place layer.
function row(l,s){let [S]=active(s),b=S;for(let i=s.o;i<l.length;i++)b+=l[i]-1;
let v=Array(b+1).fill(1n),cells=0;
for(let k=l.length-1;k>=s.o;k--){let n=l[k],lim=b-n+1,c=1n,p=0n;for(let j=0;j<=lim;j++){
 if(j)c=c*BigInt(n+j-2)/BigInt(j);p+=c*v[n-1+j];v[j]=p;cells++;
}v.length=lim+1;b=lim;}
return {v,cells};}
function blocks(l,s,v){let [S]=active(s);return children(l,s).map(([i,t])=>{
let [,a]=active(t);if(i<s.o)return [i,t,a*v[S-1]];
let delta=v[S]-(S?v[S-1]:0n),co=choose(l[i]+S-2,S);assert(delta%co===0n,"open division");return [i,t,a*(delta/co)];
});}
function unrank(l,rank){let s=initial(l),v=row(l,s).v,w=[];assert(rank>=1n&&rank<=v[0],"rank bounds");
while(s.c!==l.length){let found=false;for(let [i,t,n] of blocks(l,s,v)){if(rank>n){rank-=n;continue;}
w.push(i);let opening=t.o!==s.o;s=t;if(opening){v=null;v=row(l,s).v;}found=true;break;}assert(found,"missing child");}
assert(rank===1n,"terminal rank");return w;}
function rank(l,w){let s=initial(l),v=row(l,s).v,z=1n;for(let i of w){let found=false;for(let [j,t,n] of blocks(l,s,v)){if(i!==j){z+=n;continue;}let opening=t.o!==s.o;s=t;if(opening){v=null;v=row(l,s).v;}found=true;break;}assert(found,"illegal word");}assert(s.c===l.length,"incomplete");return z;}
let states=0,edges=0,configs=0,words=0;
for(let m=1;m<=4;m++){let l=Array(m).fill(4);function run(k){if(k<m){for(let n=4;n<=5;n++){l[k]=n;run(k+1);}return;}
 configs++;let ref=oracle(l),seen=new Set();function walk(s){let key=[s.o,s.c,...s.r].join(",");if(seen.has(key))return;seen.add(key);states++;
 let v=row(l,s).v,[S,a]=active(s);assert(a*v[S]===ref(s),"state count "+key);
 let b=blocks(l,s,v);if(b.length)assert(b.reduce((x,[,,n])=>x+n,0n)===ref(s),"partition");
 for(let [,t,n] of b){edges++;assert(n===ref(t),"block");walk(t);}
 }walk(initial(l));
 // Lexicographic direct enumeration: no counts used to generate the order.
 if(m<=3){let z=0n;function enumerate(s,w){if(s.c===m){z++;let r=rank(l,w),u=unrank(l,z);assert(r===z&&u.join(",")===w.join(","),"rank/unrank");words++;return;}
 for(let [i,t] of children(l,s))enumerate(t,[...w,i]);}enumerate(initial(l),[]);assert(z===ref(initial(l)),"enumeration");}
}run(0);}
const stress=[123,123,6],N=row(stress,initial(stress)).v[0];assert(N===10833957994079260705755737601438586150242245131059118829223333146120866657711848624n,"stress");
for(let z of [1n,2n,N/2n,N-1n,N])assert(rank(stress,unrank(stress,z))===z,"stress inverse");
// Exact count of DP cells for a conservative schedule where all earlier
// months remain active at each opening; impossible states only upper-bound.
let envelopeCells=0,maxRowCells=0;
for(let o=0;o<=47;o++){let b=47*122,cells=0;for(let k=46;k>=o;k--){b-=122;cells+=b+1;}envelopeCells+=cells;maxRowCells=Math.max(maxRowCells,cells);}
const report={configs,states,edges,words,stressInverse:5,envelopeCells,maxRowCells,verdict:"ORACLE_ONLY_NOT_NATIVE"};console.log(JSON.stringify(report));
