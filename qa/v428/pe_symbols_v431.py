"""Bounded PE32+ symbol parser for static candidate adjudication. No loader calls."""
from pe_inventory import PE

MAX_THUNKS=200000
MAX_EXPORTS=200000

class Symbols(PE):
    def __init__(self,data):
        super().__init__(data)
        if self.machine != 0x8664 or self.u16(self.u32(60)+24)!=0x20b:
            raise ValueError('x64 PE32+ required')

    def symbol_imports(self):
        result=[]
        total=0
        for idx,width,kind in ((1,20,'import'),(13,32,'delay')):
            rva,size=self.directory(idx)
            if not rva and not size: continue
            if not rva or size<width or size//width>4096:
                raise ValueError('descriptor bounds')
            for i in range(size//width):
                off=self.offset(rva+i*width,width)
                words=self.unpack('<'+'I'*(width//4),off)
                if not any(words): break
                if idx==1:
                    name,thunk=words[3],words[0] or words[4]
                else:
                    if words[0]!=1: raise ValueError('unsupported delay VA or flags')
                    name,thunk=words[1],words[4]
                if not name or not thunk:raise ValueError('missing name or lookup table')
                module=self.string(name).lower()
                if not module:raise ValueError('empty module')
                syms=[]
                while True:
                    if total>=MAX_THUNKS:raise ValueError('thunk budget')
                    value=self.unpack('<Q',self.offset(thunk,8))[0]
                    thunk+=8
                    if not value:break
                    total+=1
                    if value & (1<<63):
                        if value & ~((1<<63)|0xffff): raise ValueError('reserved ordinal bits')
                        symbol=('ordinal',value&0xffff)
                    else:
                        if value>0xffffffff:raise ValueError('invalid name RVA (possibly bound IAT)')
                        self.offset(value,2)
                        name_s=self.string(value+2)
                        if not name_s:raise ValueError('empty import symbol')
                        symbol=('name',name_s)
                    syms.append(symbol)
                result.append((kind,module,syms))
            else:raise ValueError('unterminated descriptor list')
        return result

    def export_index(self):
        rva,size=self.directory(0)
        if not rva and not size:return {}
        if not rva or size<40:raise ValueError('export directory bounds')
        at=self.offset(rva,40)
        base,nfunc,nname,fa,na,oa=self.unpack('<6I',at+16)
        if max(nfunc,nname)>MAX_EXPORTS or (nname and not nfunc):raise ValueError('export count')
        by_index={}
        for i in range(nfunc):
            target=self.u32(self.offset(fa+4*i,4))
            if not target:continue  # sparse ordinal table
            if rva<=target<rva+size:
                value=self.string(target)
                if target+len(value.encode('ascii'))+1>rva+size:raise ValueError('forwarder exceeds directory')
                by_index[i]=('forwarder',value)
            else:
                # BSS exports can be virtual-only. Require mapped image section, not file data.
                if not any(va<=target<va+max(vs,rs) for _,va,vs,_,rs in self.sections):
                    raise ValueError('export target outside mapped sections')
                by_index[i]=('direct',target)
        result={('ordinal',base+i):v for i,v in by_index.items()}
        for i in range(nname):
            name=self.string(self.u32(self.offset(na+4*i,4)))
            ordinal=self.u16(self.offset(oa+2*i,2))
            if ordinal>=nfunc or ordinal not in by_index or not name or ('name',name) in result:
                raise ValueError('bad or duplicate export name')
            result[('name',name)]=by_index[ordinal]
        return result


def split_forwarder(value):
    module,sep,symbol=value.rpartition('.')
    if not sep or not module or not symbol or any(c in module for c in '/\\:'):
        raise ValueError('malformed forwarder')
    module=module.lower()
    if not module.endswith('.dll'):module+='.dll'
    if symbol.startswith('#'):
        if not symbol[1:].isascii() or not symbol[1:].isdecimal() or not 0<int(symbol[1:])<=65535:
            raise ValueError('bad forwarded ordinal')
        return module,('ordinal',int(symbol[1:]))
    return module,('name',symbol)


def trace_symbol(module,symbol,importer,candidates,exports,*,max_depth=32,max_nodes=4096):
    """Enumerate candidate chains, never declare actual loader resolution.

    candidates(module,importer) -> iterable of exact pinned paths.
    exports(path) -> export index. All absent/cyclic/ambiguous branches preserved.
    """
    leaves=[]; nodes=0
    def visit(mod,sym,origin,chain,seen):
        nonlocal nodes
        if len(chain)>=max_depth:raise ValueError('forwarder depth budget')
        paths=sorted(set(candidates(mod,origin)))
        if not paths:
            leaves.append({'status':'NO_CANDIDATE','module':mod,'symbol':sym,'chain':chain});return
        for path in paths:
            nodes+=1
            if nodes>max_nodes:raise ValueError('forwarder node budget')
            state=(path.casefold(),sym)
            next_chain=chain+[(path,sym)]
            if state in seen:
                leaves.append({'status':'CYCLE','chain':next_chain});continue
            entry=exports(path).get(sym)
            if entry is None:
                leaves.append({'status':'NO_EXPORT','chain':next_chain});continue
            kind,v=entry
            if kind=='direct':leaves.append({'status':'DIRECT_CANDIDATE','chain':next_chain,'rva':v})
            elif kind=='forwarder':
                m,s=split_forwarder(v);visit(m,s,path,next_chain,seen|{state})
            else:raise ValueError('unknown export type')
    visit(module,symbol,importer,[],set())
    return {'status':'STATIC_CANDIDATES_ONLY','nodes':nodes,'leaves':leaves}
