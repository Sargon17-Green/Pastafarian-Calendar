"""Fixed system export resolution probe, no compiler or target DLL execution."""
import ctypes as C
import hashlib,json,os,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from pe_symbols_v431 import Symbols,split_forwarder
from pe_inventory import PE,api_map,contract_candidates
SYS=pathlib.Path(r'C:\Windows\System32')
PINS={'kernel32.dll':(807832,'0e4ee4797cf4cf19999be4ee4dd89c1fc928c8641c76db37a3340be57ebede00'),'kernelbase.dll':(3679592,'45fed3fc0b4073c037e80ff26757138ffd249a6df2000867e234e3bf860d4e8b')}
SCHEMA='fd45c0d71100c8d2bff924fc7650b1c2c869fbeea6f8d1f521315e6781de4aaa'
NAMES=('OpenThreadToken','SetThreadToken','OpenProcessToken','GetProcessMitigationPolicy','UpdateProcThreadAttribute','InitializeProcThreadAttributeList')

def choose(values,origin):
    exact=[x['host'] for x in values if x['alias'].casefold()==origin.casefold()]
    default=[x['host'] for x in values if not x['alias']]
    v=exact or default
    if len(v)!=1 or not v[0]:raise ValueError('ambiguous or missing host')
    return v[0].casefold()

def main(out):
    start=time.monotonic();r={'status':'FAIL','error':None,'compiler_executed':False,'native_executed':False,'image':os.environ.get('ImageVersion'),'commit':os.environ.get('GITHUB_SHA'),'run_id':os.environ.get('GITHUB_RUN_ID'),'attempt':os.environ.get('GITHUB_RUN_ATTEMPT'),'files':{},'exports':[]}
    def read(name,n,h):
        p=SYS/name
        if any(getattr(x.lstat(),'st_file_attributes',0)&0x400 for x in (p,*p.parents)):raise ValueError('reparse point')
        size=p.stat().st_size
        if not 0<size<=16*1024**2 or n is not None and size!=n:raise ValueError('size drift')
        b=p.read_bytes()
        if len(b)!=size or hashlib.sha256(b).hexdigest()!=h:raise ValueError('hash drift')
        r['files'][name]={'size':size,'sha256':h};return b
    try:
        if os.name!='nt' or os.environ.get('ImageOS')!='win22' or r['image']!='20261129.381.1' or os.environ.get('RUNNER_ARCH')!='X64':raise ValueError('image drift')
        pe={n:Symbols(read(n,*pin)) for n,pin in PINS.items()};idx={n:p.export_index() for n,p in pe.items()}
        mapping,prefix=api_map(PE(read('apisetschema.dll',None,SCHEMA)))
        k=C.WinDLL('kernel32',use_last_error=True)
        def bind(name,ret,*args):
            f=getattr(k,name);f.restype=ret;f.argtypes=list(args);return f
        get=bind('GetModuleHandleW',C.c_void_p,C.c_wchar_p)
        path=bind('GetModuleFileNameW',C.c_uint32,C.c_void_p,C.c_wchar_p,C.c_uint32)
        proc=bind('GetProcAddress',C.c_void_p,C.c_void_p,C.c_char_p)
        handles={}
        for n in PINS:
            h=get(n);buf=C.create_unicode_buffer(2048)
            if not h or not 0<path(h,buf,len(buf))<len(buf) or buf.value.casefold()!=str(SYS/n).casefold():raise ValueError('loaded module path')
            handles[n]=h
        for name in NAMES:
            sym=('name',name);kind,forwarder=idx['kernel32.dll'][sym]
            if kind!='forwarder':raise ValueError('expected forwarder')
            mod,target=split_forwarder(forwarder)
            mode,keys,values=contract_candidates(mod,mapping,prefix)
            if values is None:raise ValueError('expected API contract')
            chosen=choose(values,'kernel32.dll')
            if chosen!='kernelbase.dll' or target!=sym:raise ValueError('unexpected forwarder target')
            kind,rva=idx[chosen][target]
            if kind!='direct':raise ValueError('expected direct terminal')
            p=proc(handles['kernel32.dll'],name.encode('ascii'));q=proc(handles[chosen],name.encode('ascii'))
            if not p or p!=q or q-handles[chosen]!=rva:raise ValueError('observed export mismatch')
            r['exports'].append({'name':name,'forwarder':forwarder,'contract':mod,'schema_keys':keys,'mode':mode,'alias_values':values,'selected_host_model':chosen,'terminal_rva':rva,'observed_rva':q-handles[chosen],'same_pointer':True})
        r['status']='SYSTEM_FORWARDERS_OBSERVED_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    r['elapsed_ms']=round((time.monotonic()-start)*1000);out.write_text(json.dumps(r,indent=2),encoding='utf-8');print(r['status'],r['error']);return 0 if r['error'] is None else 1
if __name__=='__main__':raise SystemExit(main(pathlib.Path(sys.argv[1])))
