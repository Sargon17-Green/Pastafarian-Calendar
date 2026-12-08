"""Bounded read-only namespace observation. Never load compiler or candidate DLLs."""
import ctypes as C
import hashlib,json,os,pathlib,sys,time,winreg
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from pe_inventory import PE,api_map,contract_candidates
BIN=pathlib.Path(r'C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64')
SYS=pathlib.Path(r'C:\Windows\System32')
PAIRS=('vcruntime140.dll','msvcp140.dll','vcruntime140_1.dll','msvcp140_atomic_wait.dll')
CONTRACTS=tuple('api-ms-win-core-'+x+'.dll' for x in ('processthreads-l1-1-0','processthreads-l1-1-1','processthreads-l1-1-2','processthreads-l1-1-3','io-l1-1-0','io-l1-1-1','util-l1-1-0','appinit-l1-1-0'))+tuple('ext-ms-win-'+x+'.dll' for x in ('32-subsystem-query-l1-1-0','oobe-query-l1-1-0','core-winrt-remote-l1-1-0','com-apartmentrestriction-l1-1-0','com-suspendresiliency-l1-1-0','security-chambers-l1-1-0','gdi-edgegdi-l1-1-0'))
# First optional contract uses the actual ext-ms-win32 prefix.
CONTRACTS=tuple(x.replace('ext-ms-win-32-','ext-ms-win32-') for x in CONTRACTS)

def main(out):
    start=time.monotonic();r={'status':'FAIL','error':None,'compiler_executed':False,'native_executed':False,'image':os.environ.get('ImageVersion'),'commit':os.environ.get('GITHUB_SHA'),'run_id':os.environ.get('GITHUB_RUN_ID'),'attempt':os.environ.get('GITHUB_RUN_ATTEMPT'),'files':{},'contracts':{},'known_dlls':{},'redirection':{}}
    total=0
    def guard():
        if time.monotonic()-start>=45:raise TimeoutError('observation deadline')
    def read(p):
        nonlocal total
        guard()
        for x in (p,*p.parents):
            if getattr(x.lstat(),'st_file_attributes',0)&0x400:raise ValueError('reparse point')
        n=p.stat().st_size
        if not 0<n<=128*1024**2 or total+n>256*1024**2:raise ValueError('byte budget')
        b=p.read_bytes();total+=len(b)
        if len(b)!=n:raise ValueError('length drift')
        r['files'][str(p)]={'bytes':n,'sha256':hashlib.sha256(b).hexdigest()}
        return b
    try:
        if os.name!='nt' or os.environ.get('ImageOS')!='win22' or r['image']!='20261129.381.1' or os.environ.get('RUNNER_ARCH')!='X64':raise ValueError('image drift')
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SYSTEM\CurrentControlSet\Control\Session Manager\KnownDLLs',0,winreg.KEY_READ|winreg.KEY_WOW64_64KEY) as k:
            count=winreg.QueryInfoKey(k)[1]
            if count>1024:raise ValueError('registry budget')
            for i in range(count):
                name,value,typ=winreg.EnumValue(k,i)
                if not isinstance(value,str):raise ValueError('registry value type')
                r['known_dlls'][name]=value
        for module in PAIRS:
            for root in (BIN,SYS):read(root/module)
        for module in ('cl.exe','c1.dll','c2.dll',r'1033\clui.dll'):
            p=BIN/module;pe=PE(read(p));res=pe.directory(2)
            manifest=False
            if res[0]:
                if res[1]<16:raise ValueError('resource directory bounds')
                pos=pe.offset(res[0],16);n=pe.u16(pos+12)+pe.u16(pos+14)
                if n>1024 or 16+8*n>res[1]:raise ValueError('resource entry bounds')
                pos=pe.offset(res[0],16+8*n)
                manifest=any(pe.u32(pos+16+8*i)==24 for i in range(n))
            r['redirection'][str(p)]={'external_manifest':pathlib.Path(str(p)+'.manifest').exists(),'dot_local':pathlib.Path(str(p)+'.local').exists(),'resource_directory':list(res),'embedded_manifest_type_present':manifest}
        mapping,prefix=api_map(PE(read(SYS/'apisetschema.dll')))
        k=C.WinDLL('kernel32',use_last_error=True)
        # Query the already-loaded system module only; never load target libraries.
        get=k.GetModuleHandleW;get.argtypes=[C.c_wchar_p];get.restype=C.c_void_p
        proc=k.GetProcAddress;proc.argtypes=[C.c_void_p,C.c_char_p];proc.restype=C.c_void_p
        def export(name,prototype):
            for mod in ('kernel32.dll','kernelbase.dll'):
                h=get(mod)
                addr=proc(h,name.encode('ascii')) if h else None
                if addr:return prototype(addr),mod
            return None,None
        query,qmod=export('IsApiSetImplemented',C.WINFUNCTYPE(C.c_int,C.c_char_p))
        host,hmod=export('GetApiSetModuleBaseName',C.WINFUNCTYPE(C.c_int32,C.c_char_p,C.c_uint32,C.c_wchar_p,C.POINTER(C.c_uint32)))
        r['availability_export_module']=qmod;r['host_query_export_module']=hmod
        for name in CONTRACTS:
            guard();mode,keys,values=contract_candidates(name,mapping,prefix)
            r['contracts'][name]={'mode':mode,'keys':keys,'values':values,'implemented':bool(query(name[:-4].encode('ascii'))) if query else None}
            if host:
                buf=C.create_unicode_buffer(260);n=C.c_uint32();rc=host(name.encode('ascii'),260,buf,C.byref(n))
                r['contracts'][name]['host_query']={'hresult':f'{rc&0xffffffff:08x}','host':buf.value if rc==0 else None,'length':n.value}
        r['status']='NAMESPACE_OBSERVATION_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    r['elapsed_ms']=round((time.monotonic()-start)*1000);r['bytes_read']=total
    out.write_text(json.dumps(r,indent=2),encoding='utf-8');print(r['status'],r['error']);return 0 if r['error'] is None else 1
if __name__=='__main__':raise SystemExit(main(pathlib.Path(sys.argv[1])))
