"""Draft inert API-by-API handle count observer; no compiler or acceptance.
Preserve ctypes last-error across observation, including failed API calls.
"""
import ctypes as C
import json,os,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import win32_backend_v433 as backend
import diagnose_accounting_v436 as diag
from deadline_v435 import handle_count

CALLS=('CreateJobObjectW','SetInformationJobObject','QueryInformationJobObject',
       'CreatePipe','SetHandleInformation','GetHandleInformation',
       'InitializeProcThreadAttributeList','UpdateProcThreadAttribute',
       'DeleteProcThreadAttributeList','CreateProcessW','IsProcessInJob',
       'ResumeThread','CloseHandle')


def observed(fn,name,count,get_error,set_error,rows,limit=128):
    def wrapped(*args):
        if len(rows)>=limit:raise RuntimeError('trace row bound')
        old=get_error()
        try:before=count()
        finally:set_error(old)
        try:return fn(*args)
        finally:
            err=get_error()
            try:
                after=count()
                rows.append({'api':name,'before':before,'after':after,'delta':after-before,'last_error':err})
            finally:set_error(err)
    return wrapped


def run(cwd):
    rows=[];original=diag.Backend;old_flags=backend.CREATE_FLAGS
    if old_flags!=0x08080404:raise RuntimeError('unexpected flags')
    class TraceBackend(original):
        def __init__(self,*args):
            super().__init__(*args)
            # Exclude repetitive queries during polling; trace creation/closure only.
            for name in CALLS:
                if name=='QueryInformationJobObject':continue
                fn=getattr(self.api,name)
                setattr(self.api,name,observed(fn,name,lambda:handle_count(self),C.get_last_error,C.set_last_error,rows))
    try:
        backend.CREATE_FLAGS=0x0008040c;diag.Backend=TraceBackend
        r=diag.probe('fast',cwd)
    finally:diag.Backend=original;backend.CREATE_FLAGS=old_flags
    r.update(api_trace=rows,observed_flags=0x0008040c,scope='draft API-by-API observer; counts do not identify handles')
    return r

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=2:raise SystemExit('fixed Windows diagnostic only')
    r=run(pathlib.Path(sys.argv[1]).resolve(strict=True));print(json.dumps(r,separators=(',',':')));raise SystemExit(0 if r['status']=='OBSERVATION_ONLY' else 1)
