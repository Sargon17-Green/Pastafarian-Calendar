"""Read-only RT_MANIFEST extraction, bounded XML metadata. No target loading."""
import hashlib,json,os,pathlib,sys,time,xml.etree.ElementTree as ET
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from pe_inventory import PE
BIN=pathlib.Path(r'C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64')
PINS={'cl.exe':(677736,'e87e78b3ef6580b75aebda843f8a22e874612d9f766344046551399f898eb226'),'c1.dll':(3429728,'3b82d58d21354fdb611efdd5ab82ec0484acfa5f3de37ca6bea42c630ff2c24a'),'c2.dll':(10456376,'e2fdfd6505cd6e9b670922733a914fbf22cae5d226943290548f24eaf699267a'),r'1033\clui.dll':(617312,'791ea64118970a0b934201576fa843febffb68bbb58fbf43948e4a539c673f42')}

def manifests(pe):
    base,size=pe.directory(2)
    if not base or size<16:return []
    def off(rel,n):
        if rel<0 or rel+n>size:raise ValueError('resource bounds')
        return pe.offset(base+rel,n)
    def entries(rel):
        p=off(rel,16);n=pe.u16(p+12)+pe.u16(p+14)
        if n>1024:raise ValueError('entry budget')
        p=off(rel,16+8*n)
        return [pe.unpack('<II',p+16+8*i) for i in range(n)]
    result=[]
    for t,d in entries(0):
        if t!=24:continue
        if not d&0x80000000:raise ValueError('manifest type not directory')
        for ident,langs in entries(d&0x7fffffff):
            if ident&0x80000000 or not langs&0x80000000:raise ValueError('unsupported manifest name')
            for lang,data in entries(langs&0x7fffffff):
                if lang&0x80000000 or data&0x80000000 or len(result)>=32:raise ValueError('manifest language or count')
                rva,n,cp,res=pe.unpack('<IIII',off(data,16))
                if not 0<n<=65536 or res:raise ValueError('manifest size or reserved')
                pos=pe.offset(rva,n);b=pe.data[pos:pos+n]
                result.append((ident,lang,cp,b))
    return result

def describe(b):
    # Strict supported XML encodings; reject DTD/entity declarations before parse.
    text=b.decode('utf-16') if b.startswith((b'\xff\xfe',b'\xfe\xff')) else b.decode('utf-8-sig')
    text=text.rstrip('\0')
    if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():raise ValueError('DTD forbidden')
    root=ET.fromstring(text)
    nodes=list(root.iter())
    if len(nodes)>512:raise ValueError('XML node budget')
    def local(x):return x.tag.rsplit('}',1)[-1]
    return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'root':local(root),'dependencies':[{'tag':local(x),'identities':[y.attrib for y in x.iter() if local(y)=='assemblyIdentity']} for x in nodes if local(x)=='dependency'],'file_elements':[x.attrib for x in nodes if local(x)=='file'],'element_names':sorted({local(x) for x in nodes})}

def main(out):
    start=time.monotonic();r={'status':'FAIL','error':None,'compiler_executed':False,'native_executed':False,'commit':os.environ.get('GITHUB_SHA'),'run_id':os.environ.get('GITHUB_RUN_ID'),'attempt':os.environ.get('GITHUB_RUN_ATTEMPT'),'image':os.environ.get('ImageVersion'),'files':{}}
    try:
        if os.name!='nt' or os.environ.get('ImageOS')!='win22' or r['image']!='20261129.381.1' or os.environ.get('RUNNER_ARCH')!='X64':raise ValueError('image drift')
        for name,(n,h) in PINS.items():
            p=BIN/name
            if any(getattr(x.lstat(),'st_file_attributes',0)&0x400 for x in (p,*p.parents)):raise ValueError('reparse point')
            if p.stat().st_size!=n:raise ValueError('size drift')
            b=p.read_bytes()
            if len(b)!=n or hashlib.sha256(b).hexdigest()!=h:raise ValueError('pin drift')
            rows=[dict(id=i,lang=l,codepage=c,**describe(v)) for i,l,c,v in manifests(PE(b))]
            if not rows:raise ValueError('manifest missing')
            r['files'][name]={'sha256':h,'manifests':rows}
        r['status']='MANIFEST_OBSERVATION_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    r['elapsed_ms']=round((time.monotonic()-start)*1000);out.write_text(json.dumps(r,indent=2),encoding='utf-8');print(r['status'],r['error']);return 0 if r['error'] is None else 1
if __name__=='__main__':raise SystemExit(main(pathlib.Path(sys.argv[1])))
