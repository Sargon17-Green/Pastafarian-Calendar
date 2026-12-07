"""Stage35 QA-only enumeration reversal; production source is never modified."""
from pathlib import Path
import hashlib
import sys

LOCK = 'cdd29e0187c13d89969fd50b60af4e994575f971'

def prepare(path):
    raw = path.read_bytes()
    actual = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    assert actual == LOCK, (actual, LOCK)
    text = raw.decode('utf-8')
    declaration = 'var I,J,L,H:Int64; P,Q,LowDay,HighDay:TBigInt; A:TCandidatosAno;'
    call = '  Result:=Selecionar(C,C,BigFromInt64(5000),10,A);'
    assert text.count(declaration) == 1 and text.count(call) == 1
    text = text.replace(declaration, declaration + ' SeedTmp:TCandidatoAno;')
    text = text.replace(call, '''  { QA-only seed: reverse enumeration before the PATCH17 selector. }
  for I:=0 to (Length(A) div 2)-1 do begin
    SeedTmp:=A[I]; A[I]:=A[High(A)-I]; A[High(A)-I]:=SeedTmp;
  end;
''' + call)
    path.write_bytes(text.encode('utf-8'))

if __name__ == '__main__':
    assert len(sys.argv) == 3 and sys.argv[1] == 'prepare'
    prepare(Path(sys.argv[2]))
