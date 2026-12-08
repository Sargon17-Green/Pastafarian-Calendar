"""Self-only, bounded object-type corroboration. No names, no compiler authority."""
import ctypes as C
import json,os,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from handle_identity_v438 import Observer,diff
from trace_handles_v436 import run

class UnicodeString(C.Structure):
    _fields_=[('length',C.c_uint16),('maximum',C.c_uint16),('buffer',C.c_void_p)]

def decode_type(buf,returned):
    size=C.sizeof(buf);base=C.addressof(buf)
    if not C.sizeof(UnicodeString)<=returned<=size:raise ValueError('return length')
    u=UnicodeString.from_buffer(buf)
    if not 0<u.length<=u.maximum<=512 or u.length%2 or u.maximum%2 or not u.buffer:raise ValueError('string lengths')
    if not base+C.sizeof(UnicodeString)<=u.buffer<=base+returned-u.length:raise ValueError('string pointer outside response')
    s=C.string_at(u.buffer,u.length).decode('utf-16-le')
    if not s.isprintable() or not 0<len(s)<=128:raise ValueError('type label')
    return s

class TypeQuery:
    def __init__(self):
        if os.name!='nt' or C.sizeof(UnicodeString)!=16:raise RuntimeError('Windows x64 only')
        self.dll=C.WinDLL('ntdll',use_last_error=True)
        self.query=self.dll.NtQueryObject
        self.query.restype=C.c_int32
        self.query.argtypes=[C.c_void_p,C.c_uint32,C.c_void_p,C.c_uint32,C.POINTER(C.c_uint32)]
    def type(self,h):
        if not isinstance(h,int) or h<=0:raise ValueError('invalid handle value')
        buf=C.create_string_buffer(4096);n=C.c_uint32()
        rc=self.query(h,2,buf,len(buf),C.byref(n))
        out={'handle':h,'ntstatus':f'{rc & 0xffffffff:08x}','returned':n.value,'type':None}
        if rc==0:out['type']=decode_type(buf,n.value)
        return out

def main(root):
    start=time.monotonic();r={'status':'FAIL','error':None,'compiler_executed':False,'native_calendar_executed':False,'snapshots':{},'traces':[],'queries':[]}
    def guard():
        if time.monotonic()-start>=20:raise TimeoutError('suite deadline')
    def snap(name):
        guard();s=o.snapshot();r['snapshots'][name]=s
        if s['before']!=s['after'] or s['after']!=len(s['rows']):raise ValueError('snapshot count mismatch')
        return s['rows']
    def query(h,phase):
        guard();before=o.count();v=q.type(h);after=o.count();v.update(phase=phase,before=before,after=after);r['queries'].append(v)
        if before!=after:raise RuntimeError('query count drift')
        return v
    try:
        q=TypeQuery();o=Observer();a=snap('baseline1');b=snap('baseline2')
        if any(diff(a,b).values()):raise RuntimeError('idle snapshot drift')
        h=o.event(None,0,0,None)
        if not h:raise C.WinError(C.get_last_error())
        try:
            if query(h,'positive_event')['type']!='Event':raise RuntimeError('positive control mismatch')
        finally:
            if not o.close(h):raise C.WinError(C.get_last_error())
        c=snap('after_control')
        if any(diff(b,c).values()):raise RuntimeError('control residue')
        last=c;added=[]
        for i in (1,2):
            cwd=root/('probe-'+str(i));cwd.mkdir();t=run(cwd);r['traces'].append(t)
            if t['status']!='OBSERVATION_ONLY':raise RuntimeError('probe failed')
            now=snap('probe'+str(i));delta=diff(last,now)
            r['delta'+str(i)]=delta
            if i==1:added=[x['handle'] for x in delta['added']]
            if len(added)>16:raise ValueError('query budget')
            table={x['handle']:x for x in now}
            for h in added:
                if h not in table:raise ValueError('residual handle missing')
                v=query(h,'probe'+str(i));v['pss_type']=table[h]['type']
                if v['type'] and v['pss_type'] and v['type']!=v['pss_type']:raise ValueError('type disagreement')
            after=snap('after_query'+str(i))
            if any(diff(now,after).values()):raise ValueError('query snapshot drift')
            last=after
        r['status']='OBSERVATION_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    r['elapsed_ms']=round((time.monotonic()-start)*1000,3)
    return r

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=2:raise SystemExit('fixed Windows diagnostic only')
    r=main(pathlib.Path(sys.argv[1]).resolve(strict=True));print(json.dumps(r,separators=(',',':')));raise SystemExit(0 if r['status']=='OBSERVATION_ONLY' else 1)
