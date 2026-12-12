#!/usr/bin/env python3
"""قياس كلفة الإزاحة وتتبّع عودة الدوال دون تنفيذ المفسّر أو تحرير الجداول."""
from pathlib import Path
import json,sys,subprocess,resource
import stage23_heap_model as m

PIN='19ec025382f32d2a5d4d0b77a56eefa67331da96643b7897c7550664f1072215'
HERE=Path(__file__).resolve().parent
INC=HERE/'stage23_shadow_returns.inc'


def generate(dst,source,profile):
    original=(HERE/'stage23_heap_model.cpp').read_bytes()
    assert m.sha(original)==profile['model_sha256']=='a0cf28e55563dc3592fbeaca67c1f7f92a9c76f0201920f96b535c97ade5ae4f'
    assert m.sha(Path(m.__file__).read_bytes())==profile['generator_sha256']
    code=m.translate(*[(source/'src'/n).read_bytes() for n in ('bigint.false','monster_bootstrap.false')])
    assert m.sha(code.encode())==profile['generated_sha256']
    (dst/'generated.inc').write_text(code)
    cpp=original.decode()
    mods=[
        ('cap=80000000','cap=150000000'),
        ('vector<int> live;', 'vector<int> live;\n#include "stage23_shadow_returns.inc"'),
        ('assert(top>=0 && top<cap);cell[top++]=x;', 'assert(top>=floor_addr && top<cap);cell[top++]=x;'),
        ('assert(top>0);return cell[--top];','assert(top>floor_addr);return cell[--top];'),
        ('assert(0<=x && x<z);','valid(x);++checked_reads;'),
        ('if(id>=1 && id<=4)assert(z==before);','finish(id,before,cell[top-1]);'),
        ('range_live(0,base+22);','range_live(0,input_end);range_live(base,22);'),
        ('assert(i>=boundary || alive[i]);','valid(i);assert(i>=boundary || alive[i]);'),
        ('base=boundary=z;\n        for(int i=0;i<base;', '''input_end=z;
        assert(cin>>floor_addr && floor_addr>input_end && floor_addr<cap/2);
        base=boundary=z=top=floor_addr;
        for(int i=0;i<input_end;'''),
        ('cout<<endl;', '''cout<<endl;
        cout<<"A "<<checked_reads<<" "<<multi<<" "<<input_end<<" "<<z;
        for(int id=0;id<=40;++id)cout<<" "<<totals[id]<<" "<<links[id];
        cout<<endl;return 0;''')]
    for left,right in mods:
        assert cpp.count(left)==1
        cpp=cpp.replace(left,right)
    # لا يمكن لمبادلة فوق المكدس أن تكتب أسفل قاعدة النداء.
    code=code.replace('assert(top>=2);swap(', 'assert(top>=floor_addr+2);swap(')
    assert 'swap(' in code
    (dst/'generated.inc').write_text(code)
    (dst/'rebase.cpp').write_text(cpp)
    exe=dst/'rebase'
    m.run(['g++','-std=c++17','-O2','-I',str(HERE),str(dst/'rebase.cpp'),'-o',str(exe)],dst/'compile',60)
    return exe


def cross(exe,i,row,entry):
    inp=sum(map(m.limbs,row['pair']),[])
    first=entry['heap']
    prefix=43+len(inp)
    shift=first-prefix
    raw=(' '.join(map(str,[i,len(inp),*inp,first]))+'\n').encode()
    trace=m.run([str(exe)],exe.parent/f'case_{i}',60,raw)
    lines=trace.splitlines()
    assert len(lines)==13 and lines[0]==f'P {i} {first}'
    for sample,expected in zip(lines[1:10],entry['snapshots'],strict=True):
        vals=list(map(int,sample.split()[1:]))
        vals[1]-=shift
        assert sample.startswith('S ') and vals==expected
    roots=list(map(int,lines[10].split()[1:]))
    assert [a-shift for a in roots[:9]]==entry['roots'] and roots[9]==entry['cells']
    assert roots[12:]==entry['shifted'] and lines[10].startswith('R ')
    assert lines[11].startswith('V ') and list(map(int,lines[11].split()[1:]))==sum(map(m.limbs,row['finalBowls']),[])+row['returnOrder']
    assert lines[12].startswith('A ')
    reads,n,begin,z,*counts=map(int,lines[12].split()[1:])
    assert begin==prefix and z==first+shift and z*24>2**31 and len(counts)==82
    calls,links=counts[::2],counts[1::2]
    assert calls[40]==1 and links[40]==entry['cells'] and calls[25]==3591
    print(i,z,reads,sum(calls),flush=True)
    return dict(index=i,base=first,input_end=prefix,modeled_end=z,token_bytes=z*24,
                calls=calls,closure_entries=links,reads=reads,nonempty=n,trace_sha256=m.sha(trace.encode()))


def main():
    if not __debug__:
        raise RuntimeError("يلزم تفعيل التأكيدات")
    src,corpus,profiles,dst=[Path(x).resolve() for x in sys.argv[1:5]]
    indices=list(map(int,sys.argv[5:]))
    assert indices and all(0<=i<55 for i in indices) and len(set(indices))==len(indices)
    assert subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD']).decode().strip()==m.PIN
    assert m.sha(corpus.read_bytes())==m.CORPUS and m.sha(profiles.read_bytes())==PIN
    rows=json.loads(corpus.read_bytes())['records']
    profiles=json.loads(profiles.read_bytes())
    dst.mkdir(parents=True,exist_ok=False)
    exe=generate(dst,src,profiles)
    cases=[cross(exe,i,rows[i],profiles['cases'][i]) for i in indices]
    results=dict(project_id='PC-BRANCH-FALSE-ARABIC',source_sha=m.PIN,profiles_sha256=PIN,
                 corpus_sha256=m.CORPUS,tool_sha256=m.sha(Path(__file__).read_bytes()),
                 checks_sha256=m.sha(INC.read_bytes()),cpp_sha256=m.sha((dst/'rebase.cpp').read_bytes()),
                 generated_sha256=m.sha((dst/'generated.inc').read_bytes()),native_executed=False,
                 physical_release=False,stage_acceptance=False,cases=cases)
    (dst/'result.json').write_text(json.dumps(results,sort_keys=True,separators=(',',':'))+'\n')
    print(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)


if __name__=='__main__':
    main()
