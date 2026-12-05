/* PC-BRANCH-LOGO-IDO — Stage2 acceptance audit, 2026-12-05.
Exact prior QA HEAD 0e67293ccd242e34cf6f6485844475c532f62f85; canonical ad001c6aeeb6c758f5004b206a656fec5d6fc403.
Run 47435232436/job145398583040 SUCCESS; artifact15894678948 SHA256
b4fe7bcd4de6d80b7c82b3db8431d963c15a0879001244862f2d757b2d626285,
CRC PASS, manifest 11/11; Native exit0, 70/70, 857.46s, RSS23152KiB.
Run 47417054951 failed on driver marker syntax despite exit0; preserved.
ACCEPT ONLY bounded five-primitive integration QA. No full calendar date PASS.
The frozen normative reference blob 1c6665771bcb1b1ebec5ee0be0b861bb1c3cf376
ends in nr.calendar.date (year, catalog cutlet, day in cutlet, catalog month,
day in month). The successful driver never calls that oracle or produces
those fields. Its four streams use a single context; ASK(1,11/12) is not
adjacent-year selection. qa.gy has bounded anchor/coverage but no year walk.
Remaining: actual adjacent year traversal; name count/unrank (ASK 5,22 and
5,33); month count (3,30), constrained lengths (3,31), weaving (4,32);
materialize cutlets; lookup final date; promote tested algorithms into
production only on authorized ref; exact-SHA Native + independent final-date
differential + all applicable regressions. No oracle calls in candidate.
First missing combinatorial primitive: ordered distinct names from 17/47
catalog IDs, 1-based lexicographic rank, exact arbitrary integer.
Host prototype below uses mixed radix, independently compared to literal
ordered enumeration (n<=7) and real-catalog boundary/inverse checks.
Expected {"exhaustive":16064,"boundary":256,"invalid":132}. Node: node qa/logo_final_date_names_host_audit.js
This is host QA only, no Logo Native or canonical code change.
Next implement equivalent exact BI rank/unrank in isolated Logo QA; test
all small exhaustive cases and real 17/47 catalog boundaries, malformed
ranks, and ASK(5,22)/(5,33) integration under existing resource caps.
*/
function falling(n,k){let p=1n;for(let j=0;j<k;j++)p*=BigInt(n-j);return p}

function unrank(n,k,r){if(!Number.isInteger(n)||!Number.isInteger(k)||n<1||k<1||k>n||typeof r!=="bigint"||r<1n||r>falling(n,k))return null;const pool=Array.from({length:n},(_,i)=>i+1),out=[];let q=r-1n;for(let i=0;i<k;i++){const b=falling(n-i-1,k-i-1);const j=Number(q/b);q%=b;out.push(pool.splice(j,1)[0]);}return out;}

function rank(n,k,p){if(!Number.isInteger(n)||!Number.isInteger(k)||n<1||k<1||k>n||!Array.isArray(p)||p.length!==k)return null;const pool=Array.from({length:n},(_,i)=>i+1);let r=1n;for(let i=0;i<k;i++){const j=pool.indexOf(p[i]);if(j<0)return null;r+=BigInt(j)*falling(n-i-1,k-i-1);pool.splice(j,1);}return r;}

function* literal(pool,k,p=[]){if(k===0){yield p;return;}for(let i=0;i<pool.length;i++)yield* literal(pool.filter((_,j)=>j!==i),k-1,[...p,pool[i]]);}

function run(){let exhaustive=0,boundary=0,invalid=0;for(let n=1;n<=7;n++)for(let k=1;k<=n;k++){let i=0n;for(const p of literal(Array.from({length:n},(_,j)=>j+1),k)){i++;if(String(unrank(n,k,i))!==String(p)||rank(n,k,p)!==i)throw Error("exhaustive");exhaustive++;}if(i!==falling(n,k))throw Error("count");}for(const n of [17,47])for(let k=1;k<=n;k++){const N=falling(n,k);for(const r of new Set([1n,N,(N+1n)/2n,N>1n?N-1n:1n])){const p=unrank(n,k,r);if(rank(n,k,p)!==r||new Set(p).size!==k||p.some(x=>x<1||x>n))throw Error("boundary");boundary++;}for(const r of [0n,N+1n]){if(unrank(n,k,r)!==null)throw Error("invalid");invalid++;}}for(const p of [[1,1],[0,2],[1,48],[1]]){if(rank(47,2,p)!==null)throw Error("invalid rank");invalid++;}return {exhaustive,boundary,invalid};}
console.log(JSON.stringify(run()));
