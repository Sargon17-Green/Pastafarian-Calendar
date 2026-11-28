// Independent Post55 phase oracle, sections A-K and AC of main README.
// Normative commit 56bc4173aae4975ded019ef5ab5a36249f1424df; README blob 74c424b44eadd4ece3f29072ddbf873236557604.
// Phase-only: never generates complete date expectations.
function sauce(c,t,mutant=false){
const F=-15055671n,M=(1n<<127n)-1n,save=x=>((x-1n)%M+M)%M+1n,tag=d=>d>=F?2n*(d-F)+1n:2n*(F-d),abs=x=>x<0n?-x:x;
const nums=[tag(c),tag(t),abs(t-c)+1n,tag(c)+tag(t),t<c?1n:t===c?2n:3n];
const stones=[[17n,29n,43n,71n,101n]];
for(let i=2;i<=46;i++){const [w,b,s,m,r]=stones.at(-1);stones.push([save(w*w+3n*b+BigInt(i)),save(b*b+5n*s+w),save(s*s+7n*m+b),save(m*m+11n*r+s),save(r*r+13n*w+m)]);}
const drop=new Map(),hidden=[];
for(let k=1;k<=7;k++){let K=BigInt(k),st=stones[k-1],x=save(nums[0]+(2n*K+1n)*nums[1]+(3n*K+1n)*nums[2]+(4n*K+2n)*nums[3]+(4n*K+4n)*nums[4]+st.reduce((a,b)=>a+b,0n));for(let r=1;r<=7;r++)x=save(x*x+3n*x+st[(r-1)%5]+BigInt(r));drop.set(1-k,x);hidden.push(x);}
const primes=[3n,5n,7n,11n,13n,17n,19n,23n,29n,31n,37n,41n,43n,47n];
for(let i=1;i<=46;i++){let st=stones[i-1],p=drop.get(i-1),q=drop.get(i-3),r=drop.get(i-7),x=save(st.reduce((a,b,j)=>a+b*nums[j],0n)+p+3n*q+5n*r+BigInt(i));for(let j=0;j<11;j++)x=save(x*x+primes[j]*x+primes[j+1]*p+primes[j+2]*q+primes[j+3]*r+st[j%5]);drop.set(i,x);}
const perm=rank=>{const pool=[0,1,2,3,4,5],out=[];for(let k=5;k>=0;k--){let f=1;for(let j=2;j<=k;j++)f*=j;out.push(pool.splice(Math.floor(rank/f),1)[0]);rank%=f;}return out;};
let bowls=[17n,19n,23n,29n,31n,37n].map((p,j)=>{let b=BigInt(j+1),s=nums[0]+b*nums[1]+nums[2]+nums[3]+nums[4]+p*p;return save(s*s+b);}),order=[];
for(let i=1;i<=46;i++){let d=drop.get(i),st=stones[i-1];order=perm(Number((d-1n)%720n));let old=bowls.slice(),next=old.slice();for(let j=0;j<6;j++){let b=order[j],p=old[order[(j+5)%6]],n=old[order[(j+1)%6]],pour=j<3?save(d*d+st[j]*old[b]+BigInt((3+2*j)*i)):0n,u=old[b]+2n*p+3n*n+pour+d+st[j%5];next[b]=save(u*u+5n*p*n+BigInt(i*(j+1)));}bowls=next;}
const order46=order.map(i=>i+1);
for(let r=1;r<=12;r++){let raw=bowls.reduce((a,b)=>a+b,0n),s=save(raw+149n*BigInt(r)),o=perm(Number((s-1n)%720n)),old=bowls.slice(),next=old.slice();for(let j=0;j<6;j++){let b=o[j],p=old[o[(j+5)%6]],n=old[o[(j+1)%6]],u=old[b]+3n*p+5n*n+(mutant?raw:s)+BigInt(r+(j+1)**2);next[b]=save(u*u+7n*p*n);}bowls=next;}
return {nums,hidden,first:drop.get(1),last:drop.get(46),order46,bowls};
}
const encode=x=>JSON.stringify(x,(_,v)=>typeof v==='bigint'?v.toString():v);
const expected={
  "nums": [
    "1",
    "1",
    "1",
    "2",
    "2"
  ],
  "hidden": [
    "119390830530032782664128530203002080344",
    "11877236279154673426874867061566696749",
    "24217814924229232987463457533828175476",
    "166629231917547214614573522551290204247",
    "81202913407267092008896220686064041568",
    "73551520026920072430116213847585486272",
    "6164285870955721082771365327359496898"
  ],
  "first": "56644603826892212324764499696091907135",
  "last": "141872771689426650819909896585756512282",
  "order46": [
    4,
    5,
    2,
    3,
    6,
    1
  ],
  "bowls": [
    "65286679584284972964194865805379907599",
    "127720283375330263615328810127751035299",
    "54364069496183805843611594721403108554",
    "93072329024469476118876155742008280619",
    "54867842942953573450868747713087920246",
    "111207247632761530752404582123499651367"
  ]
};
const mutant=[
  "67068226522203060890658143482200172502",
  "156830781782038036265833091137164500083",
  "27860245395513113590943202859639481773",
  "154958270957687565769906933601352753179",
  "83762519477527209919484977230999195024",
  "154633989471499313687998830839607736513"
];
const f=-15055671n;
if(encode(sauce(f,f))!==JSON.stringify(expected))throw Error('normative phase checkpoint mismatch');
if(encode(sauce(f,f,true).bowls)!==JSON.stringify(mutant))throw Error('historical mutant discriminator mismatch');
if(encode(sauce(f,f,true).bowls)===encode(sauce(f,f).bowls))throw Error('mutant not killed');
console.log('POST55_PHASE_ORACLE_PASS canonical=26 mutant_bowls=6; COMPLETE_DATE_EXPECTED=NOT_GENERATED');

module.exports={sauce};
