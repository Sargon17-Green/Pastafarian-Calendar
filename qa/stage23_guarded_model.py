#!/usr/bin/env python3
"""توقع مستقل لحجم تجربة الاحتفاظ المحروسة، دون تشغيل المفسر."""
import json, sys
from pathlib import Path
import stage23_heap_model as model


def main():
    if not __debug__:
        raise RuntimeError('يلزم تفعيل التأكيدات')
    source,overlay,corpus,out=map(Path,sys.argv[1:])
    out=out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    big=(source/'src/bigint.false').read_bytes()
    raw=(source/'src/monster_bootstrap.false').read_bytes()
    code=overlay.read_bytes()
    assert model.sha(raw)==model.BOOT and model.sha(big)==model.BIG
    assert model.sha(code)=='b1e155c47cb4079b473a27339e546539959783fa7e0675dd26631ae58793792e'
    assert code[:len(raw)].replace(b'41h',b'25h')==raw and code.count(b'41h')==19
    model.BOOT=model.sha(code)
    inc=model.translate(big,code)
    (out/'generated.inc').write_text(inc)
    template=(model.HERE/'stage23_heap_model.cpp').read_bytes()
    assert model.sha(template)=='a0cf28e55563dc3592fbeaca67c1f7f92a9c76f0201920f96b535c97ade5ae4f'
    # تتغير قاعدة الكومة بعمليتين إضافيتين. يُحصى المرور في المسارين دون فرض النتيجة.
    cpp=template.decode()
    edits=[('id<=40','id<=42'),('z==41','z==43'),('put(41);append();put(43+cell[42]);','put(43);append();put(45+cell[44]);'),
           ('int shifted, shift_site;','int shifted, shift_site, counts[43];'),
           ('int f=get(id),','++counts[id];int f=get(id),'),
           ('cout<<endl;',r'cout<<endl<<"C "<<counts[25]<<" "<<counts[41]<<" "<<counts[42]<<endl;')]
    for before,after in edits:
        assert cpp.count(before)==1
        cpp=cpp.replace(before,after)
    (out/'profile.cpp').write_text(cpp)
    exe=out/'profile'
    model.run(['g++','-std=c++17','-O2',str(out/'profile.cpp'),'-o',str(exe)],out/'compile',60)
    assert model.sha(corpus.read_bytes())==model.CORPUS
    row=json.loads(corpus.read_bytes())['records'][1]
    cells=sum(map(model.limbs,row['pair']),[])
    obs=model.run([str(exe)],out/'guard',60,(' '.join(map(str,[1,len(cells),*cells]))+'\n').encode())
    lines=obs.splitlines()
    assert lines[0]=='P 1 64' and lines[-1]=='C 0 3591 3591'
    assert [int(i) for i in lines[-2].split()[1:]]==sum(map(model.limbs,row['finalBowls']),[])+row['returnOrder']
    assert lines[-3].startswith('R ') and lines[-3].endswith(' 0 0')
    delta=int(lines[-3].split()[1])+4-64
    print(json.dumps(dict(op40_delta=delta,single=126+delta,double=95+2*delta,
                          native_executed=False,stage_acceptance=False,trace_sha256=model.sha(obs.encode()))))


if __name__=='__main__':
    main()
