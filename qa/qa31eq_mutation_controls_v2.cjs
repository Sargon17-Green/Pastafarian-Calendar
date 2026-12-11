const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const code=fs.readFileSync(process.argv[2],'utf8');
const start=code.indexOf('function run('),end=code.indexOf('function evaluate(');
assert(start>=0&&end>start);
const prefix=code.slice(start,end);
function load(s){return vm.runInNewContext(s+';run',{},{timeout:1000});}
const baseline=load(prefix);
const tests=[
['subtract','push(pop()-a)','push(a-pop())','23-.@', '', ['-1']],
['floor_div','a===0n?0n:floor(b,a)','a===0n?0n:b/a','03-2/.@','',['-2']],
['floor_mod','b-floor(b,a)*a','b%a','03-2%.@','',['1']],
['underflow','a.pop()??0n','a.pop()??1n','.@','',['0']],
['duplicate','push(a);push(a);return','push(a);return','7:..@','',['7','7']],
['swap','push(a);push(b);break','push(b);push(a);break','12\\..@','',['1','2']],
['jump','move(safe(pop()));break','move(safe(pop())-1);break','2j98a..@','',['10','0']],
['trampoline','case"#":move();break','case"#":break','#9a..@','',['10','0']],
['iterate','for(let i=0;i<n;i++)op(t,depth+1)','for(let i=0;i<n-1;i++)op(t,depth+1)','1231k+.@','',['6']],
['iterate_zero','if(n>0){x=xx;y=yy;','if(n>=0){x=xx;y=yy;','120k+.@','',['2']],
['block_transfer','transfer(st,t,n);else for(let i=0;i< -n;i++)push(0n)','transfer(st,t,n,true);else for(let i=0;i< -n;i++)push(0n)','122{2}..@','',['2','1']],
['offset','ox=x+dx;oy=y+dy;break','ox=0;oy=0;break','0{785p0}a5g.@','',['7']],
['stack_under','transfer(t,st,n,true)','transfer(t,st,n,false)','120{4u....0}@','',['1','2','0','0']],
['get','push(get(a+ox,b+oy))','push(get(a+ox+1,b+oy))','785p85g.@','',['7']],
['put','mem.set(key(a+ox,b+oy),pop())','mem.set(key(a+ox+1,b+oy),pop())','785p85g.@','',['7']],
['eof','else reflect();break;case"."','else push(0n);break;case"."','~@','',null]
];
const result=[];
for(let [name,needle,replace,src,input,want] of tests){
  if(name==='duplicate') {needle='case":":a=pop();push(a);push(a);break';replace='case":":a=pop();push(a);break';}
  assert.equal(prefix.split(needle).length,2,name);
  const a=baseline(src,input,1000), b=load(prefix.replace(needle,replace))(src,input,1000);
  const positive=want===null?!!a.error&&a.error.includes('wrap unsupported'):!a.error&&JSON.stringify(a.out)===JSON.stringify(want);
  const rejected=want===null?!b.error:!!b.error||JSON.stringify(b.out)!==JSON.stringify(want);
  result.push({name,positive,rejected,baseline:a.out,baseline_error:a.error,mutant:b.out,mutant_error:b.error});
}
console.log(JSON.stringify(result,null,2)); if(!result.every(x=>x.positive&&x.rejected))process.exitCode=1;
