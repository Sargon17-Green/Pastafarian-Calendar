"""Pinned static symbol candidates only. No compiler or target execution."""
import hashlib,json,os,pathlib,sys,time,zipfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from pe_symbols_v431 import Symbols,trace_symbol
from pe_inventory import PE,api_map,contract_candidates

ARCHIVE_SHA='d7a0c6ab7ee93209ca9e163a9af0b202536f522ca23175afb00a331c2b523692'
CENSUS_SHA='fc5e0fe2419de0f849b39263dd7c9841d9999a1227a8e25c339000e41d42eb6b'
BIN=pathlib.Path(r'C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64')
SYSTEM=pathlib.Path(r'C:\Windows\System32')

def sha(b):return hashlib.sha256(b).hexdigest()

def main(archive,out):
    start=time.monotonic();status='FAIL';error=None;total=0;nodes=0;size=0
    counts={k:{'symbols':0,'no_direct':0,'mixed':0,'multiple_direct':0} for k in ('import','delay')}
    files={};cache={};visited=set();gaps=set();lookups={};pending=[]
    kind='import'
    def guard():
        if time.monotonic()-start>=155:raise TimeoutError('symbol census deadline')
    def read(path,n,h):
        nonlocal total
        guard()
        for p in (path,*path.parents):
            if getattr(p.lstat(),'st_file_attributes',0)&0x400:raise ValueError('reparse: '+str(p))
        if n<1 or n>128*1024**2 or total+n>1024**3 or path.stat().st_size!=n:raise ValueError('file size or budget: '+str(path))
        b=path.read_bytes();total+=len(b);guard()
        if len(b)!=n or sha(b)!=h:raise ValueError('file hash drift: '+str(path))
        return b
    def load(path):
        k=str(path).casefold()
        if k not in cache:
            if k not in files:raise ValueError('unpinned read')
            f=files[k];p=pathlib.Path(f['path']);pe=Symbols(read(p,f['size'],f['sha256']))
            cache[k]=(pe.symbol_imports(),pe.export_index())
        return cache[k]
    def candidates(module,origin):
        guard()
        if not module or pathlib.PureWindowsPath(module).name!=module or ':' in module:raise ValueError('unsafe module')
        mode,keys,values=contract_candidates(module,mapping,prefixes)
        hosts=sorted({v['host'] for v in values if v['host']}) if values is not None else [module]
        paths=[]
        for host in hosts:
            if pathlib.PureWindowsPath(host).name!=host or ':' in host:raise ValueError('unsafe host')
            for root in (BIN,SYSTEM):
                p=root/host;k=str(p).casefold()
                if p.is_file():
                    if k in files:paths.append(files[k]['path'])
                    else:gaps.add((kind,origin,module,str(p)))
                elif k in files:raise ValueError('pinned candidate disappeared: '+str(p))
        key=(kind,origin,module)
        lookups[key]={'kind':kind,'origin':origin,'module':module,'mode':mode,'keys':keys,'hosts':hosts,'paths':sorted(set(paths))}
        if len(lookups)>30000 or len(gaps)>10000:raise ValueError('lookup budget')
        return paths
    try:
        if os.environ.get('ImageOS')!='win22' or os.environ.get('ImageVersion')!='20261129.381.1' or os.environ.get('RUNNER_ARCH')!='X64':raise ValueError('image drift')
        if archive.stat().st_size!=178566 or sha(archive.read_bytes())!=ARCHIVE_SHA:raise ValueError('prior archive drift')
        with zipfile.ZipFile(archive) as z:
            if len(z.namelist())!=7 or z.testzip() is not None:raise ValueError('prior archive CRC')
            i=z.getinfo('pe-census.json')
            if i.file_size>32*1024**2:raise ValueError('prior census size')
            b=z.read(i)
        if sha(b)!=CENSUS_SHA:raise ValueError('prior census drift')
        old=json.loads(b)
        if old['commit']!='7cb4bec9f0a76dec09fdb58b018fa5688decec1a' or old['run_id']!='48156662770' or old['attempt']!='1' or len(old['files'])!=343 or old['compiler_executed'] is not False:raise ValueError('prior receipt mismatch')
        for f in old['files']:
            p=pathlib.Path(f['path']);k=str(p).casefold()
            if k in files or not any(p.is_relative_to(r) for r in (BIN,SYSTEM)):raise ValueError('prior pin invalid')
            files[k]=f
        schema=SYSTEM/'apisetschema.dll'
        mapping,prefixes=api_map(PE(read(schema,schema.stat().st_size,old['apisetschema_sha256'])))
        pending=[str(BIN/x) for x in ('cl.exe','c1.dll','c2.dll',r'1033\clui.dll')]
        with (out/'symbols.jsonl').open('wb') as log:
            while pending:
                guard();origin=pending.pop(0);key=origin.casefold()
                if key in visited:continue
                if len(visited)>=343:raise ValueError('visited budget')
                imports,_=load(origin);visited.add(key)
                for kind,module,syms in imports:
                    for sym in syms:
                        guard();c=counts[kind];c['symbols']+=1
                        if sum(v['symbols'] for v in counts.values())>100000:raise ValueError('symbol budget')
                        res=trace_symbol(module,sym,origin,candidates,lambda p:load(p)[1],max_nodes=512)
                        nodes+=res['nodes']
                        if nodes>2000000:raise ValueError('global node budget')
                        leaves=res['leaves'];direct=sum(x['status']=='DIRECT_CANDIDATE' for x in leaves)
                        if not direct:c['no_direct']+=1
                        if direct and direct<len(leaves):c['mixed']+=1
                        if direct>1:c['multiple_direct']+=1
                        if kind=='import':
                            for leaf in leaves:
                                for p,_ in leaf.get('chain',[]):
                                    if p.casefold() not in visited:pending.append(p)
                        row=json.dumps({'origin':origin,'kind':kind,'module':module,'symbol':sym,'trace':res},separators=(',',':')).encode()+b'\n'
                        size+=len(row)
                        if size>64*1024**2:raise ValueError('report budget')
                        log.write(row)
        status='STATIC_SYMBOL_OBSERVATION_ONLY'
    except Exception as e:error=type(e).__name__+': '+str(e)
    finally:
        (out/'receipt.json').write_text(json.dumps({'status':status,'error':error,'run_id':os.environ.get('GITHUB_RUN_ID'),'commit':os.environ.get('GITHUB_SHA'),'attempt':os.environ.get('GITHUB_RUN_ATTEMPT'),'counts':counts,'parsed_paths':sorted(cache),'regular_reachable_paths':sorted(visited),'candidate_gaps':sorted(gaps),'lookups':list(lookups.values()),'nodes':nodes,'bytes_read':total,'elapsed_ms':round((time.monotonic()-start)*1000),'compiler_executed':False,'native_executed':False,'scope':'pinned static candidates only; no loader proof; delay imports from regular reachable paths only'},indent=2),encoding='utf-8')
    print(status,error,counts,len(visited),len(cache),len(gaps))
    return 0 if status=='STATIC_SYMBOL_OBSERVATION_ONLY' else 1

if __name__=='__main__':raise SystemExit(main(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2])))
