"""Bounded same-process handle count observation. No compiler authority."""
import json,os,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from trace_handles_v436 import run

COUNT=6

def repeat(root):
    start=time.monotonic();rows=[];error=None;status='FAIL'
    try:
        for i in range(COUNT):
            if time.monotonic()-start>=20:raise TimeoutError('repeat deadline')
            cwd=root/('iteration-'+str(i+1));cwd.mkdir()
            r=run(cwd);rows.append(r)
            if r['status']!='OBSERVATION_ONLY' or r['compiler_executed'] is not False or r['native_calendar_executed'] is not False:raise RuntimeError('iteration failed')
        if time.monotonic()-start>=20:raise TimeoutError('repeat deadline')
        status='OBSERVATION_ONLY'
    except Exception as e:error=type(e).__name__+': '+str(e)
    return {'status':status,'error':error,'iterations':rows,'pid':os.getpid(),'elapsed_ms':round((time.monotonic()-start)*1000,3),'compiler_executed':False,'native_calendar_executed':False,'scope':'same-process repeated counts; no identity or leak acceptance'}

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=2:raise SystemExit('fixed Windows diagnostics only')
    result=repeat(pathlib.Path(sys.argv[1]).resolve(strict=True));print(json.dumps(result,separators=(',',':')));raise SystemExit(0 if result['status']=='OBSERVATION_ONLY' else 1)
