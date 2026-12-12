#!/usr/bin/env python3
"""فحص مستقل لحدود القراءة على المدخلات المثبتة. لا يشغّل مفسر الإنتاج."""
from pathlib import Path
import argparse, hashlib, json, os, re, resource, signal, subprocess, time

HERE = Path(__file__).resolve().parent
PIN = '09b43bec1afab26d2a9c42dedfd50d73063fa7d4'
BIG = '6f33aa5732ed20b5b783918b6910c83955684f531670ee7e692650ff588017f3'
BOOT = '71c50735f6476656317a89dc6f9c8e38e834b372523e7475a449364a0c6ef518'
CORPUS = '76eb0d4818237ce6dda4b44696762884ca5bbbe2c3924515dd71915a265f22be'
LINES = [670,671,672,673,674,675,677,678,679]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def translate(big, boot):
    assert sha(big)==BIG and sha(boot)==BOOT
    before = big.decode()
    for body in ('[z;1+z:]a:', '[z;\\-1-ø]g:', '[z;\\-ø]h:'):
        assert before.count(body)==1
        before=before.replace(body,'')
    lines=boot.decode().splitlines()
    for i in LINES:
        lines[i-1]+=f' @{i} '
    source=re.sub(r'\{[^}]*\}',' ',before+'\n'+'\n'.join(lines))
    assert not re.search(r'[agh]:',source)
    pattern=r'\s+|@[0-9]+|a;!|g;!|h;!!|[a-z][:;]|[0-9]+|"[A-Z0-9_]+"|[][\\?#!_%$+*/=<>~&|-]'
    tokens=re.findall(pattern,source)
    assert ''.join(tokens)==source
    blocks=[[]]
    nest=[0]
    for t in tokens:
        if t.isspace():
            continue
        if t=='[':
            blocks[nest[-1]].append(len(blocks))
            nest.append(len(blocks))
            blocks.append([])
        elif t==']':
            nest.pop()
        else:
            blocks[nest[-1]].append(t)
    assert nest==[0]
    direct={'a;!':'append();','g;!':'load(__LINE__);','h;!!':'invoke();','!':'call(pop());',
            '%':'pop();++drops;','\\':'assert(top>=2);swap(cell[top-1],cell[top-2]);',
            '$':'assert(top);put(cell[top-1]);','_':'put(checked(-1LL*pop()));','~':'put(~pop());'}
    def convert(seq):
        for t in seq:
            if type(t)==int:
                yield f'put({-1000000000-t});'
            elif t in direct:
                yield direct[t]
            elif t.isdigit():
                yield f'put({t});'
            elif t.startswith('@'):
                yield 'stage('+t[1:]+');'
            elif t.startswith('"'):
                yield f'cerr<<{t}<<endl;abort();'
            elif t.endswith(';'):
                yield f"put(regv['{t[0]}']);"
            elif t.endswith(':'):
                yield f"regv['{t[0]}']=pop();"
            elif t=='?':
                yield '{int f=pop();if(pop())call(f);}'
            elif t=='#':
                yield '{int b=pop(),c=pop();while(true){call(c);if(!pop())break;call(b);}}'
            else:
                assert t in '+-*/<>=&|'
                expr='-(a'+('==' if t=='=' else t)+'b)' if t in '<>=' else 'checked(a'+t+'b)'
                yield '{long long b=pop(),a=pop();'+('assert(b);' if t=='/' else '')+'put('+expr+');}'
    cpp=['void call(int id){switch(id){']
    for i,b in enumerate(blocks[1:],1):
        cpp+=[f'case {-1000000000-i}:']+list(convert(b))+['return;']
    cpp+=['default: abort();}}','void setup(){']+list(convert(blocks[0]))+['}']
    return '\n'.join(cpp)+'\n'


def limits():
    resource.setrlimit(resource.RLIMIT_AS,(2**31,2**31))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))


def run(args,path,seconds,data=None):
    start=time.monotonic()
    with path.with_suffix('.out').open('xb') as out, path.with_suffix('.err').open('xb') as err:
        with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=out,stderr=err,preexec_fn=limits,start_new_session=True) as p:
            try:
                p.communicate(data,timeout=seconds)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid,signal.SIGKILL)
                p.wait()
                raise
            assert p.returncode==0 and time.monotonic()-start<=seconds, path
    assert not path.with_suffix('.err').read_bytes()
    return path.with_suffix('.out').read_text()


def limbs(x):
    length=max(1,(abs(x).bit_length()+8)//9)
    return [(x>0)-(x<0),length]+[(abs(x)>>(9*i))&511 for i in range(length)]


def main():
    if not __debug__:
        raise RuntimeError('يلزم تفعيل التأكيدات')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('corpus',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('indices',type=int,nargs='+')
    a=ap.parse_args()
    assert len(set(a.indices))==len(a.indices) and all(0<=i<55 for i in a.indices)
    assert subprocess.check_output(['git','-C',str(a.source),'rev-parse','HEAD']).decode().strip()==PIN
    text=a.corpus.read_bytes()
    assert sha(text)==CORPUS
    rows=json.loads(text)['records']
    out=a.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    generated=translate(*[(a.source/'src'/p).read_bytes() for p in ('bigint.false','monster_bootstrap.false')])
    (out/'generated.inc').write_text(generated)
    exe=out/'model'
    run(['g++','-std=c++17','-O2','-I',str(out),str(HERE/'stage23_heap_model.cpp'),'-o',str(exe)],out/'compile',60)
    report={'project_id':'PC-BRANCH-FALSE-ARABIC','source_pin':PIN,'corpus_sha256':CORPUS,
            'model_sha256':sha((HERE/'stage23_heap_model.cpp').read_bytes()),
            'generator_sha256':sha(Path(__file__).read_bytes()),'generated_sha256':sha(generated.encode()),
            'native_interpreter_executed':False,'stage_acceptance':False,'physical_release':False,'cases':[]}
    for idx in a.indices:
        row=rows[idx]
        inputs=sum(map(limbs,row['pair']),[])
        request=(' '.join(map(str,[idx,len(inputs),*inputs]))+'\n').encode()
        obs=run([str(exe)],out/f'case_{idx}',60,request)
        lines=obs.splitlines()
        prefix=43+len(inputs)
        assert lines[0]==f'P {idx} {prefix}' and len(lines)==12
        snapshots=[]
        prev=prefix
        for line,n in zip(lines[1:10],LINES,strict=True):
            assert line.startswith('S ')
            k,z,delta,live,total,old,drops=map(int,line.split()[1:])
            assert k==n and z==prev+delta and z>=live>=prefix+22 and 0<=old<=total
            assert drops%23==0
            snapshots.append([k,z,delta,live,total,old,drops])
            prev=z
        assert lines[10].startswith('R ') and lines[11].startswith('V ')
        handles=list(map(int,lines[10].split()[1:]))
        expected=sum(map(limbs,row['finalBowls']),[])+row['returnOrder']
        assert list(map(int,lines[11].split()[1:]))==expected
        assert len(handles)==14 and handles[9]==len(expected)+11
        assert handles[0]==prev-3
        if idx==1:
            assert prev+1==73235460
        report['cases'].append(dict(index=idx,heap=prev+1,roots=handles[:9],cells=handles[9],
                                    snapshots=snapshots,shifted=handles[12:],trace_sha256=sha(obs.encode())))
        print(idx,prev+1,handles[9],flush=True)
    (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    main()
