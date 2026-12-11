// QA31EQ — чектелген, булакка бекитилген Befunge-98 эсептегичи.
// Linux: timeout 30s node --max-old-space-size=128 qa/qa31eq_source_evaluator.cjs src/work_counts.b98
// Чектүү модель; жалпы интерпретатор эмес. Салыштыруу маанилери QA31EP натыйжасынан алынган.
const fs=require('node:fs'),crypto=require('node:crypto');
const cases={
  "epoch_forward_one": "0 0 0 1\n",
  "epoch_reverse_one": "0 1 0 0\n",
  "forward_short": "0 1 0 2\n",
  "foundation_cross": "1 15055672 1 15055670\n",
  "foundation_neighbor_forward": "1 15055671 1 15055670\n",
  "foundation_neighbor_reverse": "1 15055670 1 15055671\n",
  "invalid_big_sign": "2 10 0 10\n",
  "invalid_target_zero_sign": "0 0 1 0\n",
  "invalid_zero_sign": "1 0 0 0\n",
  "large_values": "0 170141183460469231731687303715884105728 1 170141183460469231731687303715884105727\n",
  "mixed_small": "1 1 0 1\n",
  "negative_positive": "1 987654321 0 123456789\n",
  "positive_negative": "0 123456789 1 987654321\n",
  "recent_anchor_equal": "0 2461319 0 2461319\n",
  "recent_anchor_next": "0 2461319 0 2461320\n",
  "reverse_short": "0 2 0 1\n",
  "zero_equal": "0 0 0 0\n"
};
const expected={
  "epoch_forward_one": [
    "30111343",
    "30111345",
    "2",
    "60222688",
    "3",
    "170141183460469231731687303715884105727",
    "1"
  ],
  "epoch_reverse_one": [
    "30111345",
    "30111343",
    "2",
    "60222688",
    "1",
    "1",
    "170141183460469231731687303715884105727"
  ],
  "forward_short": [
    "30111345",
    "30111347",
    "2",
    "60222692",
    "3",
    "1",
    "2"
  ],
  "foundation_cross": [
    "2",
    "3",
    "3",
    "5",
    "3",
    "170141183460469231731687303715869050055",
    "170141183460469231731687303715869050057"
  ],
  "foundation_neighbor_forward": [
    "1",
    "3",
    "2",
    "4",
    "3",
    "170141183460469231731687303715869050056",
    "170141183460469231731687303715869050057"
  ],
  "foundation_neighbor_reverse": [
    "3",
    "1",
    "2",
    "4",
    "1",
    "170141183460469231731687303715869050057",
    "170141183460469231731687303715869050056"
  ],
  "invalid_big_sign": [
    "-1",
    "-1",
    "-1",
    "-1",
    "-1",
    "-1",
    "-1"
  ],
  "invalid_target_zero_sign": [
    "-1",
    "-1",
    "-1",
    "-1",
    "-1",
    "-1",
    "-1"
  ],
  "invalid_zero_sign": [
    "-1",
    "-1",
    "-1",
    "-1",
    "-1",
    "-1",
    "-1"
  ],
  "large_values": [
    "340282366920938463463374607431798322799",
    "340282366920938463463374607431738100112",
    "340282366920938463463374607431768211456",
    "680564733841876926926749214863536422911",
    "1",
    "1",
    "170141183460469231731687303715884105727"
  ],
  "mixed_small": [
    "30111341",
    "30111345",
    "3",
    "60222686",
    "3",
    "170141183460469231731687303715884105726",
    "1"
  ],
  "negative_positive": [
    "1945197300",
    "277024921",
    "1111111111",
    "2222222221",
    "3",
    "170141183460469231731687303714896451406",
    "123456789"
  ],
  "positive_negative": [
    "277024921",
    "1945197300",
    "1111111111",
    "2222222221",
    "1",
    "123456789",
    "170141183460469231731687303714896451406"
  ],
  "recent_anchor_equal": [
    "35033981",
    "35033981",
    "1",
    "70067962",
    "2",
    "2461319",
    "2461319"
  ],
  "recent_anchor_next": [
    "35033981",
    "35033983",
    "2",
    "70067964",
    "3",
    "2461319",
    "2461320"
  ],
  "reverse_short": [
    "30111347",
    "30111345",
    "2",
    "60222692",
    "1",
    "2",
    "1"
  ],
  "zero_equal": [
    "30111343",
    "30111343",
    "1",
    "60222686",
    "2",
    "170141183460469231731687303715884105727",
    "170141183460469231731687303715884105727"
  ]
};
function run(src,input,limit=1000000){let rows=src.split("\n"),mem=new Map(),ss=[[]],st=ss[0],out=[],x=0,y=0,dx=1,dy=0,ox=0,oy=0,read=0,steps=0,counts={},last=[],maxDepth=0,maxStacks=1;const safe=n=>{if(n>100000n||n< -100000n)throw Error("coordinate bound");return Number(n)};const key=(a,b)=>a+","+b;const get=(a,b)=>mem.get(key(a,b))??BigInt(rows[b]?.charCodeAt(a)||32);const pop=(a=st)=>a.pop()??0n;const push=(v,a=st)=>{if(a.length>=4096||v>=(1n<<512n)||v<=-(1n<<512n))throw Error("stack/value bound");a.push(v);maxDepth=Math.max(maxDepth,a.length)};const move=(n=1)=>{x+=dx*n;y+=dy*n;if(x<0||y<0||x>1530||y>2014)throw Error("wrap unsupported")};const floor=(a,b)=>{let q=a/b;if(a%b!==0n&&((a<0n)!=(b<0n)))q--;return q};let halted=false;const reflect=()=>{dx=-dx;dy=-dy};const blockcount=()=>{let n=safe(pop());if(Math.abs(n)>4096)throw Error("block count");return n};const transfer=(from,to,n,reverse=false)=>{let a=[];for(let i=0;i<n;i++)a.push(pop(from));if(!reverse)a.reverse();for(let v of a)push(v,to)};
function op(c,depth=0){if(++steps>limit)throw Error("step cap");counts[c]=(counts[c]||0)+1;if(c>="0"&&c<="9"||c>="a"&&c<="f"){push(BigInt(parseInt(c,16)));return}let a,b;switch(c){case" ":break;case">":dx=1;dy=0;break;case"<":dx=-1;dy=0;break;case"v":dx=0;dy=1;break;case"^":dx=0;dy=-1;break;case"x":dy=safe(pop());dx=safe(pop());if(!dx&&!dy)throw Error("zero delta");break;case"j":move(safe(pop()));break;case"#":move();break;case"+":a=pop();push(pop()+a);break;case"-":a=pop();push(pop()-a);break;case"*":a=pop();push(pop()*a);break;case"/":a=pop();b=pop();push(a===0n?0n:floor(b,a));break;case"%":a=pop();b=pop();push(a===0n?0n:b-floor(b,a)*a);break;case"!":push(pop()===0n?1n:0n);break;case"`":a=pop();push(pop()>a?1n:0n);break;case":":a=pop();push(a);push(a);break;case"\\":a=pop();b=pop();push(a);push(b);break;case"$":pop();break;case"g":b=safe(pop());a=safe(pop());push(get(a+ox,b+oy));break;case"p":b=safe(pop());a=safe(pop());if(mem.size>=50000)throw Error("memory cap");mem.set(key(a+ox,b+oy),pop());break;case"~":if(read<input.length)push(BigInt(input.charCodeAt(read++)));else reflect();break;case".":if(out.length>=20)throw Error("output cap");out.push(pop().toString());break;case"@":halted=true;break;case"_":dx=pop()===0n?1:-1;dy=0;break;case"|":dy=pop()===0n?1:-1;dx=0;break;case"r":reflect();break;case"[":[dx,dy]=[dy,-dx];break;case"]":[dx,dy]=[-dy,dx];break;case"w":a=pop();b=pop();if(b<a)[dx,dy]=[dy,-dx];else if(b>a)[dx,dy]=[-dy,dx];break;case"{":{let n=blockcount(),t=[];if(ss.length>=16)throw Error("stack count");if(n>=0)transfer(st,t,n);else for(let i=0;i< -n;i++)push(0n);push(BigInt(ox));push(BigInt(oy));ss.push(t);st=t;maxStacks=Math.max(maxStacks,ss.length);ox=x+dx;oy=y+dy;break}case"}":{if(ss.length===1){reflect();break}let n=blockcount(),t=ss[ss.length-2];oy=safe(pop(t));ox=safe(pop(t));if(n>=0)transfer(st,t,n);else for(let i=0;i< -n;i++)pop(t);ss.pop();st=t;break}case"u":{if(ss.length===1){reflect();break}let n=blockcount(),t=ss[ss.length-2];if(n>=0)transfer(t,st,n,true);else transfer(st,t,-n,true);break}case"k":{if(depth)throw Error("nested k");let n=safe(pop());if(n<0)break;if(n>1000)throw Error("k count");let xx=x,yy=y;move();let t=String.fromCharCode(Number(get(x,y)));while(t===" "){move();t=String.fromCharCode(Number(get(x,y)))}if(!"+-*".includes(t))throw Error("k target "+t);if(n>0){x=xx;y=yy;for(let i=0;i<n;i++)op(t,depth+1)}break}default:throw Error("unsupported "+c);}}
try{while(!halted){let v=get(x,y);if(v<0n||v>127n)throw Error("nonASCII fetch "+v);let c=String.fromCharCode(Number(v));last.push([x,y,dx,dy,c,st.slice(-4).map(String)]);if(last.length>6)last.shift();op(c);if(!halted)move();}return {out,steps,opcodes:Object.keys(counts).sort().join(""),read,halt:[x,y],depth:st.length,stack_count:ss.length,offset:[ox,oy],maxDepth,maxStacks,modifiedCells:mem.size}}catch(e){return {error:String(e),steps,opcodes:Object.keys(counts).sort().join(""),read,out,last}}}
function evaluate(src,cases,expected){const tests=[["subtract","23-.@",["-1"]],["floor_div","03-2/.@",["-2"]],["floor_mod","03-2%.@",["1"]],["underflow",".@",["0"]],["swap","12\\..@",["1","2"]],["dup","7:..@",["7","7"]],["jump","2j98a.@",["10"]],["trampoline","#9a.@",["10"]],["iterate","1231k+.@",["6"]],["iterate_zero","120k+.@",["2"]],["block_transfer","121{1}..@",["2","1"]],["get_put","785p85g.@",["7"]],["character","~.@",["65"],"A"],["turn","v\n>7.@",["7"]]];const controls=tests.map(([name,src,want,input=""])=>{const r=run(src,input);const altered=want.map((v,i)=>i===0?String(BigInt(v)+1n):v);return {name,actual:r.out,expected:want,positive:!r.error&&JSON.stringify(r.out)===JSON.stringify(want),hostile_rejected:JSON.stringify(r.out)!==JSON.stringify(altered)}});const guards=[["unsupported","?@", "",100,"unsupported"],["zero_delta","00x@", "",100,"zero delta"],["step_limit","03-j@", "",20,"step cap"]].map(([name,src,input,limit,reason])=>{const r=run(src,input,limit);return{name,error:r.error,pass:!!r.error&&r.error.includes(reason)}});const results={};for(const [name,input] of Object.entries(cases))results[name]=run(src,input);let fields=0,matched=0;for(const [name,r] of Object.entries(results)){fields+=expected[name].length;matched+=expected[name].filter((v,i)=>v===r.out[i]).length;}return {results,controls,guards,fields,matched,all_halted:Object.values(results).every(r=>!r.error&&r.out.length===7&&r.stack_count===1&&r.offset.every(v=>v===0)),total_steps:Object.values(results).reduce((a,r)=>a+r.steps,0),max_steps:Math.max(...Object.values(results).map(r=>r.steps)),opcode_union:[...new Set(Object.values(results).flatMap(r=>[...r.opcodes]))].sort().join("")}}
const data=fs.readFileSync(process.argv[2]);
if(data.length!==1837194||crypto.createHash('sha256').update(data).digest('hex')!=="a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137"||crypto.createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex')!=="7418e1ec5fe88fe5c14b75710dea2d5607527f28")throw Error('Булак дал келген жок');
const result=evaluate(data.toString('ascii'),cases,expected);console.log(JSON.stringify(result,null,2));if(result.matched!==119||!result.all_halted||!result.controls.every(x=>x.positive&&x.hostile_rejected)||!result.guards.every(x=>x.pass))process.exitCode=1;
