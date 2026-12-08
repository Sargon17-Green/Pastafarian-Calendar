"""Static PE import candidate census. No compiler or target execution."""
import hashlib
import json
import os
import pathlib
import struct
import sys
import time

MAX_FILES = 512
MAX_BYTES = 1024 * 1024 * 1024
MAX_FILE = 128 * 1024 * 1024
MAX_EDGES = 20000


def sha(data):
    return hashlib.sha256(data).hexdigest()


class PE:
    def __init__(self, data):
        self.data = data
        if data[:2] != b'MZ':
            raise ValueError('MZ signature')
        p = self.u32(60)
        if data[p:p+4] != b'PE\0\0':
            raise ValueError('PE signature')
        self.machine, count, _, _, _, size, _ = self.unpack('<HHIIIHH', p+4)
        o = p+24
        magic = self.u16(o)
        if magic == 0x20b:
            self.image_base = self.unpack('<Q', o+24)[0]
            no, di = o+108, o+112
        elif magic == 0x10b:
            self.image_base = self.u32(o+28)
            no, di = o+92, o+96
        else:
            raise ValueError('optional header magic')
        self.headers = self.u32(o+60)
        if not 1 <= count <= 96 or di > o+size:
            raise ValueError('header bounds')
        self.dirs = [self.unpack('<II', di+8*i) for i in range(min(self.u32(no), (o+size-di)//8, 16))]
        self.sections = []
        for i in range(count):
            q = o+size+40*i
            name = data[q:q+8].split(b'\0', 1)[0].decode('ascii')
            vs, va, rs, raw = self.unpack('<IIII', q+8)
            if rs and raw+rs > len(data):
                raise ValueError('section file bounds')
            self.sections.append((name, va, vs, raw, rs))

    def unpack(self, fmt, at):
        if at < 0 or at+struct.calcsize(fmt) > len(self.data):
            raise ValueError('read bounds')
        return struct.unpack_from(fmt, self.data, at)

    def u16(self, at):
        return self.unpack('<H', at)[0]

    def u32(self, at):
        return self.unpack('<I', at)[0]

    def offset(self, rva, size=1):
        if 0 <= rva < self.headers and rva+size <= min(self.headers, len(self.data)):
            return rva
        for _, va, _, raw, rs in self.sections:
            if va <= rva and rva-va+size <= rs:
                return raw+rva-va
        raise ValueError('unmapped RVA')

    def string(self, rva):
        at = self.offset(rva)
        end = self.data.find(b'\0', at, min(at+1024, len(self.data)))
        if end < 0:
            raise ValueError('unterminated string')
        self.offset(rva, end-at+1)
        return self.data[at:end].decode('ascii')

    def directory(self, i):
        return self.dirs[i] if i < len(self.dirs) else (0, 0)

    def imports(self):
        out = []
        for idx, width, kind in ((1,20,'import'),(13,32,'delay')):
            rva, size = self.directory(idx)
            if not rva and not size:
                continue
            if not rva or size < width or size//width > 4096:
                raise ValueError('import directory bounds')
            for i in range(size//width):
                off = self.offset(rva+i*width, width)
                words = self.unpack('<'+'I'*(width//4),off)
                if not any(words):
                    break
                name = words[3] if idx == 1 else words[1]
                if idx == 13 and not words[0]&1:
                    name -= self.image_base
                out.append((kind,self.string(name).lower()))
            else:
                raise ValueError('missing import terminator')
        return sorted(set(out))

    def forwarders(self):
        rva,size = self.directory(0)
        if not rva and not size:
            return []
        if size < 40:
            raise ValueError('export directory bounds')
        p = self.offset(rva,40)
        count = self.u32(p+20)
        addr = self.u32(p+28)
        if count > 200000:
            raise ValueError('export count')
        if not count:
            return []
        at = self.offset(addr,count*4)
        out = set()
        for i in range(count):
            f = self.u32(at+4*i)
            if rva <= f < rva+size:
                out.add(self.string(f))
        return sorted(out)


def api_map(pe):
    sec = [s for s in pe.sections if s[0] == '.apiset']
    if len(sec) != 1:
        raise ValueError('API set section count')
    _,_,_,raw,rs = sec[0]
    data = pe.data[raw:raw+rs]
    version, size, _, count, entries, _, _ = struct.unpack_from('<7I',data)
    if version != 6 or not 28 <= size <= len(data) or count > 10000 or entries+24*count > size:
        raise ValueError('API set header')
    def u(fmt,at):
        if at < 0 or at+struct.calcsize(fmt) > size:
            raise ValueError('API set bounds')
        return struct.unpack_from(fmt,data,at)
    def st(at,n):
        if n%2 or at+n>size or at<0:
            raise ValueError('API set string bounds')
        return data[at:at+n].decode('utf-16-le').lower()
    out={}
    prefixes={}
    for i in range(count):
        _,no,nl,hl,vo,vc=u('<6I',entries+i*24)
        key=st(no,nl)+'.dll'
        if not 0 < hl <= nl or hl%2:
            raise ValueError('API set hashed length')
        prefix=st(no,hl)
        prefixes.setdefault(prefix,[]).append(key)
        if key in out or vc>128 or vo+vc*20>size:
            raise ValueError('API set duplicate or bounds')
        vals=[]
        for j in range(vc):
            _,ao,al,ho,hl=u('<5I',vo+20*j)
            vals.append({'alias':st(ao,al),'host':st(ho,hl)})
        out[key]=vals
    return out,prefixes


def contract_candidates(name,mapping,prefixes):
    if name in mapping:
        return 'EXACT_SCHEMA_NAME',[name],mapping[name]
    if name.startswith(('api-','ext-')) and name.endswith('.dll'):
        stem=name[:-4]
        prefix,sep,revision=stem.rpartition('-')
        if sep and revision.isascii() and revision.isdecimal():
            keys=sorted(prefixes.get(prefix,[]))
            if keys:
                vals=[v for key in keys for v in mapping[key]]
                return 'HASHED_PREFIX_CANDIDATES_ONLY',keys,vals
    return 'NO_SCHEMA_MATCH',[],None


def main():
    out = pathlib.Path(sys.argv[1])
    start=time.monotonic()
    status='FAIL'
    error=None
    files={}
    edges=[]
    unresolved=[]
    total=0
    binroot=pathlib.Path(r'C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64')
    system=pathlib.Path(r'C:\Windows\System32')
    def guard():
        if time.monotonic()-start>165:
            raise TimeoutError('census deadline')
    def read(path):
        nonlocal total
        guard()
        for p in (path,*path.parents):
            if getattr(p.lstat(),'st_file_attributes',0)&0x400:
                raise ValueError('reparse point: '+str(p))
        n=path.stat().st_size
        if n>MAX_FILE or total+n>MAX_BYTES:
            raise ValueError('byte budget')
        b=path.read_bytes()
        if len(b)!=n:
            raise ValueError('size drift')
        total+=n
        guard()
        return b
    try:
        if os.environ.get('ImageOS')!='win22' or os.environ.get('ImageVersion')!='20261129.381.1' or os.environ.get('RUNNER_ARCH')!='X64':
            raise ValueError('image drift')
        schema=system/'apisetschema.dll'
        raw=read(schema)
        mapping,prefixes=api_map(PE(raw))
        schema_sha=sha(raw)
        queue=[binroot/'cl.exe',binroot/'c1.dll',binroot/'c2.dll',binroot/'1033'/'clui.dll']
        while queue:
            guard()
            path=queue.pop(0)
            key=str(path).lower()
            if key in files:
                continue
            if len(files)>=MAX_FILES:
                raise ValueError('file budget')
            b=read(path)
            pe=PE(b)
            if pe.machine!=0x8664:
                raise ValueError('unexpected PE machine: '+str(path))
            imports=pe.imports()
            forwarders=pe.forwarders()
            files[key]={'path':str(path),'size':len(b),'sha256':sha(b),'machine':pe.machine,'forwarders':forwarders}
            for kind,name in imports:
                guard()
                if len(edges)>=MAX_EDGES:
                    raise ValueError('edge budget')
                if not name or pathlib.PureWindowsPath(name).name!=name:
                    raise ValueError('unsafe import name')
                match_mode,schema_keys,variants=contract_candidates(name,mapping,prefixes)
                names=sorted({v['host'] for v in variants if v['host']}) if variants is not None else [name]
                candidates=[]
                for host in names:
                    if pathlib.PureWindowsPath(host).name!=host:
                        raise ValueError('unsafe host name')
                    for root in (binroot,system):
                        p=root/host
                        if p.is_file():
                            candidates.append(str(p))
                            queue.append(p)
                edge={'from':str(path),'kind':kind,'name':name,'api_set_match':match_mode,'schema_keys':schema_keys,'api_set_values':variants,'candidates':sorted(set(candidates))}
                edges.append(edge)
                if not candidates:
                    unresolved.append(edge)
        status='STATIC_CANDIDATE_CENSUS' if not unresolved else 'UNRESOLVED_STATIC_IMPORTS'
    except Exception as e:
        error=type(e).__name__+': '+str(e)
    finally:
        result={'status':status,'error':error,'commit':os.environ.get('GITHUB_SHA'),'run_id':os.environ.get('GITHUB_RUN_ID'),'attempt':os.environ.get('GITHUB_RUN_ATTEMPT'),'image_version':os.environ.get('ImageVersion'),'python':sys.executable,'python_version':sys.version,'apisetschema_sha256':locals().get('schema_sha'),'files':list(files.values()),'edges':edges,'unresolved':unresolved,'bytes_read':total,'elapsed_ms':round((time.monotonic()-start)*1000),'compiler_executed':False,'native_executed':False,'scope':'static direct and delay imports; exact schema names and hashed-prefix candidates only, not loader resolution; all export forwarder strings recorded, not resolved; no loader or dynamic-load proof'}
        (out/'pe-census.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(status,len(files),len(edges),len(unresolved),result['elapsed_ms'])
    return 0 if status=='STATIC_CANDIDATE_CENSUS' else 1


if __name__=='__main__':
    raise SystemExit(main())
