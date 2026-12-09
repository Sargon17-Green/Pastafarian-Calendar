// Sauce-p immikkut naatsorsorneqarnera. Node.js BigInt.
import {readFileSync} from 'node:fs';
function sauce(c,t){
 const M=(1n<<127n)-1n,F=-15055671n,S=x=>1n+((x-1n)%M+M)%M,abs=x=>x<0n?-x:x,dc=x=>x<F?2n*(F-x):2n*(x-F)+1n;
 const C=dc(c),T=dc(t),D=abs(t-c)+1n,U=C+T,V=t<c?1n:t===c?2n:3n;
 const stone=[[17n,29n,43n,71n,101n]],drop=new Map();
 for(let i=2;i<=46;i++){let [a,b,d,e,f]=stone[i-2];stone.push([S(a*a+3n*b+BigInt(i)),S(b*b+5n*d+a),S(d*d+7n*e+b),S(e*e+11n*f+d),S(f*f+13n*a+e)])}
 for(let k=1;k<=7;k++){let K=BigInt(k),x=S(C+(2n*K+1n)*T+(3n*K+1n)*D+(4n*K+2n)*U+(4n*K+4n)*V+stone[k-1].reduce((a,b)=>a+b,0n));for(let r=1;r<=7;r++)x=S(x*x+3n*x+stone[k-1][(r-1)%5]+BigInt(r));drop.set(1-k,x)}
 const primes=[17n,19n,23n,29n,31n,37n], coeff=[3n,5n,7n,11n,13n,17n,19n,23n,29n,31n,37n,41n,43n,47n];
 let B=primes.map((p,i)=>{let b=BigInt(i+1),x=C+b*T+D+U+V+p*p;return S(x*x+b)});
 const perm=x=>{let n=Number((x-1n)%720n),a=[0,1,2,3,4,5];return [120,24,6,2,1,1].map(f=>{let q=Math.floor(n/f);n%=f;return a.splice(q,1)[0]})};
 let final;
 for(let i=1;i<=46;i++){let I=BigInt(i),st=stone[i-1],x=S(st[0]*C+st[1]*T+st[2]*D+st[3]*U+st[4]*V+drop.get(i-1)+3n*drop.get(i-3)+5n*drop.get(i-7)+I);for(let r=0;r<11;r++)x=S(x*x+coeff[r]*x+coeff[r+1]*drop.get(i-1)+coeff[r+2]*drop.get(i-3)+coeff[r+3]*drop.get(i-7)+st[r%5]);drop.set(i,x);let o=perm(x),pours=[3n,5n,7n].map((v,q)=>S(x*x+st[q]*B[o[q]]+v*I)),N=[];for(let q=0;q<6;q++){let b=o[q],p=o[(q+5)%6],n=o[(q+1)%6],u=B[b]+2n*B[p]+3n*B[n]+x+st[q%5]+(q<3?pours[q]:0n);N[b]=S(u*u+5n*B[p]*B[n]+I*BigInt(q+1))}B=N;final=o}
 for(let r=1;r<=12;r++){let R=BigInt(r),sr=S(B.reduce((a,b)=>a+b,0n)+149n*R),o=perm(sr),N=[];for(let q=0;q<6;q++){let Q=BigInt(q+1),b=o[q],p=o[(q+5)%6],n=o[(q+1)%6],u=B[b]+3n*B[p]+5n*B[n]+sr+R+Q*Q;N[b]=S(u*u+7n*B[p]*B[n])}B=N}
 return [B.reduce((v,b,i)=>v|(b<<BigInt(i*127)),0n),final.reduce((v,b,i)=>v|(BigInt(b+1)<<BigInt(i*3)),0n)];
}
const old=readFileSync('tests/tb_production_sauce.sv','utf8');
const m=[...old.matchAll(/check_case\(64'h([0-9a-f]+),64'h([0-9a-f]+),762'h([0-9a-f]+),18'h([0-9a-f]+),(\d+)\)/g)];
if(m.length!==12)throw Error('PINNED_COUNT');
for(const a of m){const [b,o]=sauce(BigInt.asIntN(64,BigInt('0x'+a[1])),BigInt.asIntN(64,BigInt('0x'+a[2])));if(b!==BigInt('0x'+a[3])||o!==BigInt('0x'+a[4]))throw Error('PINNED_MISMATCH '+a[5]);}
const cases=[[-15055671n,-9223372036854775809n],[-15055671n,9223372036854775808n],[-15055671n,-9223372036854781586n],[-15055671n,9223372036854781586n],[-9223372036854775808n,-9223372036854781586n],[9223372036854775807n,9223372036854781586n],[-9223372036854775808n,9223372036854781586n],[9223372036854775807n,-9223372036854781586n],[-295147905179352825856n,295147905179352825855n],[295147905179352825855n,-295147905179352825856n],[-295147905179352825856n,-295147905179352825856n],[295147905179352825855n,295147905179352825855n],[-211860000000015055671n,211860000000015055671n],[211860000000015055671n,-211860000000015055671n],[-295147905179352825856n,0n],[0n,295147905179352825855n],[9223372036854775808n,9223372036854775808n],[-9223372036854775809n,-9223372036854775809n]];
const tb=readFileSync('tests/tb_sauce_wide.sv','utf8');
const v=[...tb.matchAll(/check_case\(69'h([0-9a-f]+),69'h([0-9a-f]+),762'h([0-9a-f]+),18'h([0-9a-f]+),(\d+)\)/g)];
if(v.length!==cases.length)throw Error('WIDE_COUNT');
for(let i=0;i<v.length;i++){const [c,t]=cases[i],a=v[i],[b,o]=sauce(c,t);if(BigInt.asIntN(69,BigInt('0x'+a[1]))!==c||BigInt.asIntN(69,BigInt('0x'+a[2]))!==t||b!==BigInt('0x'+a[3])||o!==BigInt('0x'+a[4])||Number(a[5])!==i+1)throw Error('WIDE_MISMATCH '+i);}
console.log('BIGINT_PINNED_12_WIDE_18_PASS');
