"""Controlled flag comparison, fixed inert fixtures only; no compiler authority."""
import json,os,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import win32_backend_v433 as backend
from diagnose_accounting_v436 import probe

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=3 or sys.argv[1] not in ('fast','slow'):raise SystemExit('fixed Windows diagnostic only')
    old=backend.CREATE_FLAGS
    if old!=0x08080404:raise SystemExit('unexpected baseline flags')
    backend.CREATE_FLAGS=(old & ~0x08000000)|0x8
    if backend.CREATE_FLAGS!=0x0008040c:raise SystemExit('unexpected detached flags')
    result=probe(sys.argv[1],pathlib.Path(sys.argv[2]).resolve(strict=True))
    result.update(baseline_flags=old,observed_flags=backend.CREATE_FLAGS,scope='single flag substitution; observation only')
    print(json.dumps(result,separators=(',',':')))
    raise SystemExit(0 if result['status']=='OBSERVATION_ONLY' else 1)
