"""Stage34 isolated seeded reconstruction; never modify tracked sources."""
from pathlib import Path
import hashlib
import sys
from itertools import groupby
from stage34_tie_discovery_oracle import expected, length

LOCK = '87ce94443efb0d033d5ae16102c46958399e4c7c'

def prepare(path):
    raw = path.read_bytes()
    assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == LOCK
    text = raw.decode('utf-8')
    declaration = 'var I,J,L,H:Int64; P,Q,LowDay,HighDay:TBigInt; A:TCandidatosAno;'
    call = '  Result:=Selecionar(C,C,BigFromInt64(5000),10,A);'
    assert text.count(declaration) == text.count(call) == 1
    text = text.replace(declaration, declaration + ' SeedTmp:TCandidatoAno;')
    text = text.replace(call, '''  { QA-only seed: reverse enumeration before the unchanged stable sort. }
  for I:=0 to (Length(A) div 2)-1 do begin
    SeedTmp:=A[I]; A[I]:=A[High(A)-I]; A[High(A)-I]:=SeedTmp;
  end;
''' + call)
    path.write_bytes(text.encode('utf-8'))

def verify(path):
    cases = {(f,o) for f in range(1,5) for o in (-1,0,1)}
    summaries, rows = {}, {}
    for line in path.read_text(encoding='utf-8',errors='strict').splitlines():
        tag,*fields=line.split('\t')
        f,o,*a=map(int,fields)
        k=f,o
        assert k in cases
        if tag=='S':
            assert len(a)==4 and k not in summaries
            summaries[k]=a; rows[k]=[]
        elif tag=='P':
            assert len(a)==5 and k in rows and a[0]==len(rows[k])+1
            rows[k].append(tuple(a[1:]))
        else: raise AssertionError(tag)
    assert set(rows)==set(summaries)==cases
    total=ties=diffs=selected=0
    for f,o in sorted(cases):
        canonical=expected(f,o)
        runs=[list(run) for _,run in groupby(canonical,key=length)]
        seeded=[p for run in runs for p in reversed(run)]
        actual=rows[f,o]
        count,rank,i,j=summaries[f,o]
        assert count==len(canonical)==len(actual) and 1<=rank<=count
        assert actual==seeded and set(actual)==set(canonical)
        assert actual[rank-1][:2]==(i,j)
        diff=sum(a!=b for a,b in zip(actual,canonical))
        changed=int(actual[rank-1]!=canonical[rank-1])
        assert diff>0
        total+=count; ties+=sum(len(r)>1 for r in runs); diffs+=diff; selected+=changed
        print('SEEDED_CASE',f,o,count,rank,diff,changed,sep='\t')
    assert (total,ties,diffs)==(746,99,712) and selected>0
    print('SEEDED_NATIVE_RECONSTRUCTION',12,total,ties,diffs,selected,sep='\t')
    print('NOT_HISTORICAL_RED; NOT_PRODUCTION_DEFECT; NOT_STAGE_ACCEPTANCE')

if __name__=='__main__':
    assert len(sys.argv)==3 and sys.argv[1] in ('prepare','verify')
    (prepare if sys.argv[1]=='prepare' else verify)(Path(sys.argv[2]))
