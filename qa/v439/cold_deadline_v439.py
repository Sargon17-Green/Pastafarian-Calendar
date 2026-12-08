"""Cold detached deadline observations, original V435 strict result preserved."""
import json,os,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import win32_backend_v433 as backend
import deadline_v435 as deadline
from query_type_v439 import TypeQuery,Observer,diff

def observe(case,cwd):
    start=time.monotonic();r={'status':'FAIL','error':None,'case':case,'compiler_executed':False,'native_calendar_executed':False,'scope':'cold observation only; original V435 strict decision unchanged'}
    old=backend.CREATE_FLAGS
    try:
        if old!=0x08080404:raise ValueError('baseline flags')
        q=TypeQuery();o=Observer();a=o.snapshot();b=o.snapshot();r['baseline1']=a;r['baseline2']=b
        if any(diff(a['rows'],b['rows']).values()) or any(x['before']!=x['after'] or x['after']!=len(x['rows']) for x in (a,b)):raise ValueError('observer drift')
        # No process/pipe warmup. Run exactly the original deadline controller.
        backend.CREATE_FLAGS=0x0008040c
        result=deadline.outer(case,cwd);r['strict_v435_receipt']=result
        c=o.snapshot();r['after']=c
        if c['before']!=c['after'] or c['after']!=len(c['rows']):raise ValueError('post snapshot drift')
        delta=diff(b['rows'],c['rows']);r['delta']=delta
        if len(delta['added'])>16:raise ValueError('residual budget')
        r['types']=[q.type(x['handle']) for x in delta['added']]
        d=o.snapshot();r['after_query']=d
        if any(diff(c['rows'],d['rows']).values()) or d['before']!=d['after'] or d['after']!=len(d['rows']):raise ValueError('query drift')
        r['status']='OBSERVATION_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    finally:backend.CREATE_FLAGS=old
    r['elapsed_ms']=round((time.monotonic()-start)*1000,3)
    return r

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=3 or sys.argv[1] not in deadline.CASES:raise SystemExit('fixed Windows diagnostic only')
    result=observe(sys.argv[1],pathlib.Path(sys.argv[2]).resolve(strict=True));print(json.dumps(result,separators=(',',':')));raise SystemExit(0 if result['status']=='OBSERVATION_ONLY' else 1)
