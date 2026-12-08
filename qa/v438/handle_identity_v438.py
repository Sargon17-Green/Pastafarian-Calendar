"""Bounded self-only PSS handle type observation; no compiler authority."""
import ctypes as C
import hashlib,json,os,pathlib,sys,time
D=C.c_uint32; H=C.c_void_p; W=C.c_uint16
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))

class Entry(C.Structure):
    _fields_=[('handle',H),('flags',D),('object_type',D),('capture',D*2),
              ('basic',D*6),('creation',D*2),('type_len',W),('type_ptr',H),
              ('name_len',W),('name_ptr',H),('specific',C.c_uint64*6)]


def layout():
    return [C.sizeof(Entry),Entry.type_len.offset,Entry.type_ptr.offset,Entry.name_len.offset,Entry.name_ptr.offset,Entry.specific.offset]


def decode(row):
    def raw(ptr,n):
        if n%2 or n>8192 or (n and not ptr):raise ValueError('invalid PSS name buffer')
        return C.string_at(ptr,n) if n else b''
    if not row.handle:raise ValueError('zero handle')
    t=None; type_status='NOT_REPORTED'; type_digest=None
    if row.flags&1:
        data=raw(row.type_ptr,row.type_len);type_digest=hashlib.sha256(data).hexdigest()
        try:
            label=data.decode('utf-16-le')
            if label.endswith('\0'):label=label[:-1]
            if label and label.isprintable() and len(label)<=128:t=label;type_status='VALID'
            else:type_status='EMPTY_OR_NONPRINTABLE'
        except UnicodeDecodeError:type_status='INVALID_UTF16'
    name=hashlib.sha256(raw(row.name_ptr,row.name_len)).hexdigest() if row.flags&2 else None
    return {'handle':row.handle,'flags':row.flags,'type':t,'type_status':type_status,'type_name_bytes':row.type_len if row.flags&1 else None,'type_sha256':type_digest,'object_type':row.object_type if row.flags&1 else None,'name_sha256':name}


def diff(a,b):
    def index(rows):
        result={r['handle']:r for r in rows}
        if len(result)!=len(rows):raise ValueError('duplicate handle')
        return result
    x,y=index(a),index(b)
    return {'added':[y[k] for k in sorted(y.keys()-x.keys())],
            'removed':[x[k] for k in sorted(x.keys()-y.keys())],
            'changed':[{'before':x[k],'after':y[k]} for k in sorted(x.keys()&y.keys()) if x[k]!=y[k]]}

class Observer:
    def __init__(self):
        if os.name!='nt' or layout()!=[136,56,64,72,80,88]:raise RuntimeError('unsupported ABI')
        dll=C.WinDLL('kernel32',use_last_error=True)
        def bind(name,ret,*args):
            f=getattr(dll,name);f.restype=ret;f.argtypes=list(args);return f
        self.proc=bind('GetCurrentProcess',H)()
        self.count_fn=bind('GetProcessHandleCount',C.c_int,H,C.POINTER(D))
        self.capture=bind('PssCaptureSnapshot',D,H,D,D,C.POINTER(H))
        self.marker=bind('PssWalkMarkerCreate',D,H,C.POINTER(H))
        self.walk=bind('PssWalkSnapshot',D,H,D,H,H,D)
        self.free_marker=bind('PssWalkMarkerFree',D,H)
        self.free=bind('PssFreeSnapshot',D,H,H)
        self.event=bind('CreateEventW',H,H,C.c_int,C.c_int,C.c_wchar_p)
        self.close=bind('CloseHandle',C.c_int,H)
    def count(self):
        n=D()
        if not self.count_fn(self.proc,C.byref(n)):raise C.WinError(C.get_last_error())
        return n.value
    @staticmethod
    def check(n):
        if n:raise OSError(n,'PSS return code')
    def snapshot(self):
        start=time.monotonic();before=self.count();snap=H();marker=H();rows=[]
        self.check(self.capture(self.proc,0x0c,0,C.byref(snap)))
        try:
            self.check(self.marker(None,C.byref(marker)))
            try:
                while len(rows)<1024 and time.monotonic()-start<5:
                    row=Entry();rc=self.walk(snap,2,marker,C.byref(row),C.sizeof(row))
                    if rc==259:break
                    self.check(rc);rows.append(decode(row))
                else:raise RuntimeError('snapshot bound')
            finally:self.check(self.free_marker(marker))
        finally:self.check(self.free(self.proc,snap))
        after=self.count();diff(rows,rows)
        return {'before':before,'after':after,'rows':rows,'elapsed_ms':round((time.monotonic()-start)*1000,3)}


def main(root):
    from trace_handles_v436 import run
    start=time.monotonic();r={'status':'FAIL','compiler_executed':False,'native_calendar_executed':False,'layout':layout(),'snapshots':{},'traces':[],'comparisons':{},'error':None}
    def take(name):
        if time.monotonic()-start>=20:raise TimeoutError('suite deadline')
        v=o.snapshot();r['snapshots'][name]=v;return v['rows']
    try:
        o=Observer();a=take('baseline1');b=take('baseline2');r['comparisons']['observer_control']=diff(a,b)
        h=o.event(None,0,0,None)
        if not h:raise C.WinError(C.get_last_error())
        try:c=take('event_open');r['comparisons']['event_open']=diff(b,c)
        finally:
            if not o.close(h):raise C.WinError(C.get_last_error())
        d=take('event_closed');r['comparisons']['event_close']=diff(c,d)
        r['event_handle']=h
        if not any(x['handle']==h and x['object_type'] in (0,4) and x['type']=='Event' for x in c) or any(x['handle']==h for x in d):raise RuntimeError('positive control not observed')
        last=d
        for i in (1,2):
            cwd=root/('probe-'+str(i));cwd.mkdir();trace=run(cwd);r['traces'].append(trace)
            if trace['status']!='OBSERVATION_ONLY':raise RuntimeError('probe failed')
            now=take('after_probe'+str(i));r['comparisons']['probe'+str(i)]=diff(last,now);last=now
        r['status']='OBSERVATION_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    r['elapsed_ms']=round((time.monotonic()-start)*1000,3)
    return r

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=2:raise SystemExit('fixed Windows diagnostic only')
    r=main(pathlib.Path(sys.argv[1]).resolve(strict=True));print(json.dumps(r,separators=(',',':')));raise SystemExit(0 if r['status']=='OBSERVATION_ONLY' else 1)
