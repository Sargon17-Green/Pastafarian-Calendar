"""Compare Java class-file structural metadata for exact Kotlin distribution/Maven pairs. No loading."""
import hashlib,io,json,os,pathlib,subprocess,sys,zipfile,collections,shutil
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
COMPILER_URL="https://github.com/JetBrains/kotlin/releases/download/v1.9.0/kotlin-compiler-1.9.0.zip"
COMPILER_SHA="1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8"
MAVEN_MIRRORS=("https://maven-central.storage-download.googleapis.com/maven2/","https://repo.maven.apache.org/maven2/")
RELOCATIONS=(
 ("org/jetbrains/kotlin/protobuf","com/google/protobuf"),
 ("org/jetbrains/kotlin/com/google","com/google"),
 ("org/jetbrains/kotlin/com/intellij","com/intellij"),
 ("org/jetbrains/kotlin/com/sampullara","com/sampullara"),
 ("org/jetbrains/kotlin/org/apache","org/apache"),
 ("org/jetbrains/kotlin/org/jdom","org/jdom"),
 ("org/jetbrains/kotlin/org/picocontainer","org/picocontainer"),
 ("org/jetbrains/kotlin/org/jline","org/jline"),
 ("org/jetbrains/kotlin/org/fusesource","org/fusesource"),
 ("org/jetbrains/kotlin/net/jpountz","net/jpountz"),
 ("org/jetbrains/kotlin/one/util/streamex","one/util/streamex"),
 ("org/jetbrains/kotlin/it/unimi/dsi/fastutil","it/unimi/dsi/fastutil"),
 ("org/jetbrains/kotlin/kotlinx/collections/immutable","kotlinx/collections/immutable"),
 ("org/jetbrains/kotlin/com/fasterxml","com/fasterxml"),
 ("org/jetbrains/kotlin/org/codehaus","org/codehaus"),
 ("org/jetbrains/kotlin/javax/inject","javax/inject"),
 ("org.jetbrains.kotlin.protobuf","com.google.protobuf"),
 ("org.jetbrains.kotlin.com.google","com.google"),
 ("org.jetbrains.kotlin.com.intellij","com.intellij"),
 ("org.jetbrains.kotlin.com.sampullara","com.sampullara"),
 ("org.jetbrains.kotlin.org.apache","org.apache"),
 ("org.jetbrains.kotlin.org.jdom","org.jdom"),
 ("org.jetbrains.kotlin.org.picocontainer","org.picocontainer"),
 ("org.jetbrains.kotlin.org.jline","org.jline"),
 ("org.jetbrains.kotlin.org.fusesource","org.fusesource"),
 ("org.jetbrains.kotlin.net.jpountz","net.jpountz"),
 ("org.jetbrains.kotlin.one.util.streamex","one.util.streamex"),
 ("org.jetbrains.kotlin.it.unimi.dsi.fastutil","it.unimi.dsi.fastutil"),
 ("org.jetbrains.kotlin.kotlinx.collections.immutable","kotlinx.collections.immutable"),
 ("org.jetbrains.kotlin.com.fasterxml","com.fasterxml"),
 ("org.jetbrains.kotlin.org.codehaus","org.codehaus"),
 ("org.jetbrains.kotlin.javax.inject","javax.inject"))
RELOCATED_PREFIXES=tuple(x[0] for x in RELOCATIONS if "/" in x[0])
CANDIDATES={
 "androidExtensions":{"path":"org/jetbrains/kotlin/kotlin-android-extensions/1.9.0/kotlin-android-extensions-1.9.0.jar","sha256":"20675bbb2a7b6982a7144518a518b9a8965f90ae89b8c9878898012244a1ea33"},
 "parcelize":{"path":"org/jetbrains/kotlin/kotlin-parcelize-compiler/1.9.0/kotlin-parcelize-compiler-1.9.0.jar","sha256":"937f568ed9b27049955b6c2829823e0ea539acfcfc2956ee6d3b69e61a9ec148"}}
PAIRS=[
 ("androidCompiler","kotlinc/lib/android-extensions-compiler.jar","androidExtensions",None),
 ("androidRuntime","kotlinc/lib/android-extensions-runtime.jar","androidExtensions","kotlinx/android/"),
 ("parcelizeCompiler","kotlinc/lib/parcelize-compiler.jar","parcelize",None),
 ("parcelizeRuntime","kotlinc/lib/parcelize-runtime.jar","parcelize","kotlinx/parcelize/")]
def ck(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def unshade(value):
    for shaded,original in RELOCATIONS:value=value.replace(shaded,original)
    return value
def normalize(value):
    if isinstance(value,str):return unshade(value)
    if isinstance(value,tuple):return tuple(normalize(x) for x in value)
    if isinstance(value,list):return [normalize(x) for x in value]
    if isinstance(value,dict):return {k:normalize(v) for k,v in value.items()}
    return value
def canonical_instructions(code,constant_pool,utf):
    def cp_value(index_value,depth=0):
        ck(0<index_value<len(constant_pool) and constant_pool[index_value] is not None,"constant pool reference")
        ck(depth<20,"constant pool recursion")
        entry=constant_pool[index_value];tag=entry[0]
        if tag==1:return ("Utf8",unshade(entry[1]))
        if tag in (3,4,5,6):return (tag,entry[1].hex())
        if tag==7:return ("Class",unshade(utf(entry[1])))
        if tag==8:return ("String",unshade(utf(entry[1])))
        if tag in (9,10,11):return (tag,cp_value(entry[1],depth+1),cp_value(entry[2],depth+1))
        if tag==12:return ("NameAndType",unshade(utf(entry[1])),unshade(utf(entry[2])))
        if tag==15:return ("MethodHandle",entry[1],cp_value(entry[2],depth+1))
        if tag==16:return ("MethodType",unshade(utf(entry[1])))
        if tag in (17,18):return (tag,entry[1],cp_value(entry[2],depth+1))
        if tag==19:return ("Module",unshade(utf(entry[1])))
        if tag==20:return ("Package",unshade(utf(entry[1])))
        raise ValueError("unsupported constant pool value tag {}".format(tag))
    def u1(pos):
        ck(pos<len(code),"truncated bytecode u1");return code[pos]
    def u2(pos):
        ck(pos+2<=len(code),"truncated bytecode u2");return int.from_bytes(code[pos:pos+2],"big")
    def s2(pos):
        ck(pos+2<=len(code),"truncated bytecode s2");return int.from_bytes(code[pos:pos+2],"big",signed=True)
    def s4(pos):
        ck(pos+4<=len(code),"truncated bytecode s4");return int.from_bytes(code[pos:pos+4],"big",signed=True)
    cp_u2={0x13,0x14,0xb2,0xb3,0xb4,0xb5,0xb6,0xb7,0xb8,0xbb,0xbd,0xc0,0xc1}
    branch_s2=set(range(0x99,0xa9))|{0xc6,0xc7}
    branch_s4={0xc8,0xc9}
    fixed={0x10:1,0x11:2,0x15:1,0x16:1,0x17:1,0x18:1,0x19:1,0x36:1,0x37:1,0x38:1,0x39:1,0x3a:1,0x84:2,0xa9:1,0xbc:1}
    instructions=[];pos=0
    while pos<len(code):
        start=pos;opcode=u1(pos);pos+=1;item={"offset":start,"opcode":opcode}
        if opcode==0x12:
            item["constant"]=cp_value(u1(pos));pos+=1
        elif opcode==0x13:
            item["opcode"]=0x12
            item["constant"]=cp_value(u2(pos));pos+=2
        elif opcode in cp_u2:
            item["constant"]=cp_value(u2(pos));pos+=2
        elif opcode==0xb9:
            index_value=u2(pos);count_value=u1(pos+2);zero=u1(pos+3);pos+=4
            item.update({"constant":cp_value(index_value),"count":count_value,"zero":zero})
        elif opcode==0xba:
            index_value=u2(pos);zero=u2(pos+2);pos+=4
            item.update({"constant":cp_value(index_value),"zero":zero})
        elif opcode==0xc5:
            index_value=u2(pos);dimensions=u1(pos+2);pos+=3
            item.update({"constant":cp_value(index_value),"dimensions":dimensions})
        elif opcode in branch_s2:
            delta=s2(pos);pos+=2;item["targetOffset"]=start+delta
        elif opcode in branch_s4:
            delta=s4(pos);pos+=4;item["targetOffset"]=start+delta
        elif opcode==0xaa:
            padding=(4-(pos%4))%4;pos+=padding
            default=s4(pos);low=s4(pos+4);high=s4(pos+8);pos+=12
            ck(high>=low and high-low<=65535,"invalid tableswitch bounds")
            targets=[]
            for unused in range(high-low+1):targets.append(start+s4(pos));pos+=4
            item.update({"low":low,"high":high,"defaultOffset":start+default,"targetOffsets":targets})
        elif opcode==0xab:
            padding=(4-(pos%4))%4;pos+=padding
            default=s4(pos);pairs=s4(pos+4);pos+=8
            ck(0<=pairs<=65535,"invalid lookupswitch pair count")
            values=[]
            for unused in range(pairs):
                match=s4(pos);delta=s4(pos+4);pos+=8;values.append((match,start+delta))
            item.update({"defaultOffset":start+default,"pairs":values})
        elif opcode==0xc4:
            subopcode=u1(pos);pos+=1;index_value=u2(pos);pos+=2
            if subopcode==0x84:
                increment=int.from_bytes(code[pos:pos+2],"big",signed=True);pos+=2
                item.update({"wideOpcode":subopcode,"index":index_value,"increment":increment})
            else:item.update({"wideOpcode":subopcode,"index":index_value})
        else:
            operand_count=fixed.get(opcode,0)
            ck(pos+operand_count<=len(code),"truncated bytecode operands")
            item["operands"]=code[pos:pos+operand_count].hex();pos+=operand_count
        instructions.append(item)
    offset_to_index={item["offset"]:index for index,item in enumerate(instructions)}
    normalized=[]
    for item in instructions:
        clean={key:value for key,value in item.items() if key!="offset"}
        if "targetOffset" in clean:
            target=clean.pop("targetOffset");ck(target in offset_to_index,"branch target is not an instruction");clean["targetIndex"]=offset_to_index[target]
        if "defaultOffset" in clean:
            target=clean.pop("defaultOffset");ck(target in offset_to_index,"switch default is not an instruction");clean["defaultIndex"]=offset_to_index[target]
        if "targetOffsets" in clean:
            targets=clean.pop("targetOffsets");ck(all(target in offset_to_index for target in targets),"switch target is not an instruction");clean["targetIndices"]=[offset_to_index[target] for target in targets]
        if "pairs" in clean:
            pairs=clean.pop("pairs");ck(all(target in offset_to_index for _,target in pairs),"lookup switch target is not an instruction");clean["pairs"]=[(match,offset_to_index[target]) for match,target in pairs]
        normalized.append(clean)
    return normalized,offset_to_index

def put(n,x):(out/n).write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def fetch(urls,path,cap,expected_sha,secs=60,retry_max=30):
    failures=[]
    part=path.with_name(path.name+".part")
    for url in urls:
        try:
            if part.exists():part.unlink()
            cmd=["curl","-fsSL","--proto","=https","--proto-redir","=https","--connect-timeout","20","--max-time",str(secs),"--retry","3","--retry-all-errors","--retry-delay","2","--retry-max-time",str(retry_max),"--max-filesize",str(cap),url,"-o",str(part)]
            subprocess.run(cmd,check=True,timeout=secs+retry_max+15)
            ck(part.is_file() and 0<part.stat().st_size<=cap,"download cap")
            actual=sha(part.read_bytes())
            ck(actual==expected_sha,"SHA-256 mismatch from {}: expected {}, got {}".format(url,expected_sha,actual))
            part.replace(path)
            return {"url":url,"bytes":path.stat().st_size,"sha256":actual}
        except Exception as exc:
            failures.append({"url":url,"error":"{}: {}".format(type(exc).__name__,str(exc)[:500])})
            try:part.unlink()
            except FileNotFoundError:pass
    raise RuntimeError("all pinned download sources failed: "+json.dumps(failures,sort_keys=True))
class Reader:
    def __init__(self,b):self.b=b;self.i=0
    def take(self,n):
        ck(0<=n<=len(self.b)-self.i,"truncated class")
        v=self.b[self.i:self.i+n];self.i+=n;return v
    def u1(self):return self.take(1)[0]
    def u2(self):return int.from_bytes(self.take(2),"big")
    def u4(self):return int.from_bytes(self.take(4),"big")
def parse(b):
    q=Reader(b);ck(q.take(4)==bytes.fromhex("cafebabe"),"class magic")
    minor=q.u2();major=q.u2();count=q.u2();cp=[None]*count;i=1;tags=[]
    while i<count:
        t=q.u1();tags.append(t)
        if t==1:cp[i]=(t,q.take(q.u2()).decode("utf-8","replace"))
        elif t in (3,4):cp[i]=(t,q.take(4))
        elif t in (5,6):cp[i]=(t,q.take(8));i+=1
        elif t in (7,8,16,19,20):cp[i]=(t,q.u2())
        elif t in (9,10,11,12,17,18):cp[i]=(t,q.u2(),q.u2())
        elif t==15:cp[i]=(t,q.u1(),q.u2())
        else:raise ValueError("constant pool tag")
        i+=1
    def utf(n):
        ck(0<n<len(cp) and cp[n] and cp[n][0]==1,"utf index")
        return cp[n][1]
    def cn(n):
        ck(0<n<len(cp) and cp[n] and cp[n][0]==7,"class index")
        return utf(cp[n][1])
    def cpv(index_value):
        ck(0<index_value<len(cp) and cp[index_value] is not None,"attribute constant pool index")
        entry=cp[index_value];tag=entry[0]
        if tag==1:return unshade(entry[1])
        if tag in (3,4,5,6):return (tag,entry[1].hex())
        if tag==7:return ("Class",unshade(utf(entry[1])))
        if tag==8:return ("String",unshade(utf(entry[1])))
        if tag in (9,10,11):return (tag,cpv(entry[1]),cpv(entry[2]))
        if tag==12:return ("NameAndType",unshade(utf(entry[1])),unshade(utf(entry[2])))
        if tag==15:return ("MethodHandle",entry[1],cpv(entry[2]))
        if tag==16:return ("MethodType",unshade(utf(entry[1])))
        if tag in (17,18):return (tag,entry[1],cpv(entry[2]))
        if tag==19:return ("Module",unshade(utf(entry[1])))
        if tag==20:return ("Package",unshade(utf(entry[1])))
        raise ValueError("unsupported attribute constant tag {}".format(tag))
    def annotation_value(r):
        tag=chr(r.u1())
        if tag in "BCDFIJSZs":return (tag,cpv(r.u2()))
        if tag=="e":return ("enum",unshade(utf(r.u2())),unshade(utf(r.u2())))
        if tag=="c":return ("class",unshade(utf(r.u2())))
        if tag=="@":return ("annotation",annotation(r))
        if tag=="[":
            return ("array",[annotation_value(r) for unused in range(r.u2())])
        raise ValueError("unknown annotation element tag {}".format(tag))
    def annotation(r):
        descriptor=unshade(utf(r.u2()));values=[]
        for unused in range(r.u2()):
            name=unshade(utf(r.u2()));values.append((name,annotation_value(r)))
        values.sort(key=lambda item:item[0])
        return {"type":descriptor,"values":values}
    def offset_index(offset,offsets,code_length):
        if offsets is None:return offset
        if offset in offsets:return offsets[offset]
        ck(offset==code_length,"attribute offset is not an instruction boundary")
        return len(offsets)
    def verification_type(r,offsets=None,code_length=None):
        tag=r.u1()
        names={0:"Top",1:"Integer",2:"Float",3:"Double",4:"Long",5:"Null",6:"UninitializedThis"}
        if tag in names:return names[tag]
        if tag==7:return ("Object",unshade(cn(r.u2())))
        if tag==8:
            offset=r.u2()
            return ("Uninitialized",offset_index(offset,offsets,code_length))
        raise ValueError("unknown verification_type_info tag {}".format(tag))
    def type_annotation(r,offsets=None,code_length=None):
        target_type=r.u1()
        if target_type in (0x00,0x01):target=("type_parameter",r.u1())
        elif target_type==0x10:target=("supertype",r.u2())
        elif target_type in (0x11,0x12):target=("type_parameter_bound",r.u1(),r.u1())
        elif target_type in (0x13,0x14,0x15):target=("empty",)
        elif target_type==0x16:target=("formal_parameter",r.u1())
        elif target_type==0x17:target=("throws",r.u2())
        elif target_type in (0x40,0x41):
            rows=[]
            for unused in range(r.u2()):
                start=r.u2();length=r.u2();slot=r.u2()
                rows.append((offset_index(start,offsets,code_length),offset_index(start+length,offsets,code_length),slot))
            target=("localvar",rows)
        elif target_type==0x42:target=("catch",r.u2())
        elif target_type in (0x43,0x44,0x45,0x46):
            target=("offset",offset_index(r.u2(),offsets,code_length))
        elif target_type in (0x47,0x48,0x49,0x4a,0x4b):
            target=("type_argument",offset_index(r.u2(),offsets,code_length),r.u1())
        else:raise ValueError("unknown type_annotation target_type {}".format(target_type))
        path=[(r.u1(),r.u1()) for unused in range(r.u1())]
        return {"targetType":target_type,"target":target,"path":path,"annotation":annotation(r)}
    def attr_detail(name,raw,offsets=None,code_length=None):
        r=Reader(raw)
        if name=="Signature" and len(raw)==2:return {"value":unshade(utf(r.u2()))}
        if name=="SourceFile" and len(raw)==2:return {"value":unshade(utf(r.u2()))}
        if name in ("Synthetic","Deprecated") and len(raw)==0:return {"marker":True}
        if name=="StackMapTable":
            frames=[];previous=-1
            for unused in range(r.u2()):
                frame_type=r.u1()
                if frame_type<=63:
                    delta=frame_type;kind="same";data={}
                elif frame_type<=127:
                    delta=frame_type-64;kind="same1";data={"stack":[verification_type(r,offsets,code_length)]}
                elif frame_type==247:
                    delta=r.u2();kind="same1";data={"stack":[verification_type(r,offsets,code_length)]}
                elif 248<=frame_type<=250:
                    delta=r.u2();kind="chop";data={"count":251-frame_type}
                elif frame_type==251:
                    delta=r.u2();kind="same";data={}
                elif 252<=frame_type<=254:
                    delta=r.u2();kind="append";data={"locals":[verification_type(r,offsets,code_length) for unused2 in range(frame_type-251)]}
                elif frame_type==255:
                    delta=r.u2();kind="full"
                    data={"locals":[verification_type(r,offsets,code_length) for unused2 in range(r.u2())],"stack":[verification_type(r,offsets,code_length) for unused2 in range(r.u2())]}
                else:raise ValueError("reserved StackMapTable frame_type {}".format(frame_type))
                absolute=previous+delta+1;previous=absolute
                frames.append({"offset":offset_index(absolute,offsets,code_length),"kind":kind,**data})
            ck(r.i==len(raw),"StackMapTable tail")
            return {"frames":frames}
        if name in ("RuntimeVisibleTypeAnnotations","RuntimeInvisibleTypeAnnotations"):
            values=[type_annotation(r,offsets,code_length) for unused in range(r.u2())]
            ck(r.i==len(raw),"type annotation tail")
            values.sort(key=lambda item:json.dumps(item,sort_keys=True,ensure_ascii=False))
            return {"annotations":values}
        if name=="LocalVariableTable":
            values=[]
            for unused in range(r.u2()):
                start=r.u2();length=r.u2();var_name=unshade(utf(r.u2()));descriptor=unshade(utf(r.u2()));slot=r.u2()
                values.append({"start":offset_index(start,offsets,code_length),"end":offset_index(start+length,offsets,code_length),"name":var_name,"descriptor":descriptor,"slot":slot})
            values.sort(key=lambda item:(item["start"],item["end"],item["slot"],item["name"],item["descriptor"]))
            return {"variables":values}
        if name=="LocalVariableTypeTable":
            values=[]
            for unused in range(r.u2()):
                start=r.u2();length=r.u2();var_name=unshade(utf(r.u2()));signature=unshade(utf(r.u2()));slot=r.u2()
                values.append({"start":offset_index(start,offsets,code_length),"end":offset_index(start+length,offsets,code_length),"name":var_name,"signature":signature,"slot":slot})
            values.sort(key=lambda item:(item["start"],item["end"],item["slot"],item["name"],item["signature"]))
            return {"variables":values}
        if name=="LineNumberTable":
            values=[(offset_index(r.u2(),offsets,code_length),r.u2()) for unused in range(r.u2())]
            return {"lines":sorted(values)}
        if name=="SourceDebugExtension":return {"value":unshade(raw.decode("utf-8","replace"))}
        if name=="EnclosingMethod":
            owner=unshade(cn(r.u2()));method_index=r.u2()
            if method_index:
                nt=cp[method_index];ck(nt[0]==12,"EnclosingMethod NameAndType")
                method=(unshade(utf(nt[1])),unshade(utf(nt[2])))
            else:method=None
            return {"owner":owner,"method":method}
        if name=="InnerClasses":
            values=[]
            for unused in range(r.u2()):
                inner=r.u2();outer=r.u2();inner_name=r.u2();flags=r.u2()
                values.append({"inner":unshade(cn(inner)) if inner else None,"outer":unshade(cn(outer)) if outer else None,"innerName":unshade(utf(inner_name)) if inner_name else None,"flags":flags})
            values.sort(key=lambda item:(item["inner"] or "",item["outer"] or "",item["innerName"] or "",item["flags"]))
            return {"classes":values}
        if name in ("RuntimeVisibleAnnotations","RuntimeInvisibleAnnotations"):
            values=[annotation(r) for unused in range(r.u2())]
            values.sort(key=lambda item:json.dumps(item,sort_keys=True,ensure_ascii=False))
            return {"annotations":values}
        if name in ("RuntimeVisibleParameterAnnotations","RuntimeInvisibleParameterAnnotations"):
            params=[]
            for unused in range(r.u1()):
                values=[annotation(r) for unused2 in range(r.u2())]
                values.sort(key=lambda item:json.dumps(item,sort_keys=True,ensure_ascii=False))
                params.append(values)
            return {"parameters":params}
        if name=="Exceptions":return {"exceptions":sorted(unshade(cn(r.u2())) for unused in range(r.u2()))}
        if name=="ConstantValue":return {"value":cpv(r.u2())}
        if name=="MethodParameters":
            values=[]
            for unused in range(r.u1()):
                name_index=r.u2();flags=r.u2()
                values.append({"name":unshade(utf(name_index)) if name_index else None,"flags":flags})
            return {"parameters":values}
        if name=="AnnotationDefault":return {"value":annotation_value(r)}
        if name in ("NestHost","ModuleMainClass"):return {"class":unshade(cn(r.u2()))}
        if name in ("NestMembers","PermittedSubclasses"):return {"classes":sorted(unshade(cn(r.u2())) for unused in range(r.u2()))}
        if name=="BootstrapMethods":
            values=[]
            for unused in range(r.u2()):
                method_ref=cpv(r.u2());args=[cpv(r.u2()) for unused2 in range(r.u2())]
                values.append({"method":method_ref,"arguments":args})
            return {"bootstrapMethods":values}
        return None
    def attrs():
        names=[];source=None;code=None;semantic_code=None;semantic_detail=None;details=[];unparsed=[]
        for unused in range(q.u2()):
            name=utf(q.u2());size=q.u4();raw=q.take(size);names.append(name)
            if name=="SourceFile" and size==2:source=utf(int.from_bytes(raw,"big"))
            detail=attr_detail(name,raw)
            if detail is not None:details.append({"name":name,"value":detail})
            elif name!="Code":unparsed.append(name)
            if name=="Code":
                z=Reader(raw);max_stack=z.u2();max_locals=z.u2();body=z.take(z.u4());code=sha(body)
                exceptions=[]
                for unused2 in range(z.u2()):
                    start_pc=z.u2();end_pc=z.u2();handler_pc=z.u2();catch_type=z.u2()
                    exceptions.append((start_pc,end_pc,handler_pc,("Class",unshade(cn(catch_type))) if catch_type else None))
                nested_names=[];nested_raws=[]
                for unused3 in range(z.u2()):
                    nested_name=utf(z.u2());nested_raw=z.take(z.u4());nested_names.append(nested_name);nested_raws.append((nested_name,nested_raw))
                ck(z.i==len(raw),"code tail")
                insns,offsets=canonical_instructions(body,cp,utf)
                nested_details=[]
                for nested_name,nested_raw in nested_raws:
                    nested_detail=attr_detail(nested_name,nested_raw,offsets,len(body))
                    if nested_detail is not None:nested_details.append({"name":nested_name,"value":nested_detail})
                    else:unparsed.append(nested_name)
                nested_details.sort(key=lambda item:(item["name"],json.dumps(item["value"],sort_keys=True,ensure_ascii=False)))
                details.append({"name":"Code","value":{"nestedAttributes":nested_details}})
                canonical_exceptions=[]
                for start_pc,end_pc,handler_pc,catch_type in exceptions:
                    ck(start_pc in offsets and handler_pc in offsets,"exception handler offset")
                    end_index=offsets[end_pc] if end_pc in offsets else len(insns) if end_pc==len(body) else None
                    ck(end_index is not None,"exception end offset")
                    canonical_exceptions.append((offsets[start_pc],end_index,offsets[handler_pc],catch_type))
                semantic={"maxStack":max_stack,"maxLocals":max_locals,"instructions":insns,"exceptions":canonical_exceptions}
                semantic_code=sha(json.dumps(semantic,sort_keys=True).encode())
                semantic_detail=semantic
        details.sort(key=lambda item:(item["name"],json.dumps(item["value"],sort_keys=True,ensure_ascii=False)))
        return names,source,code,semantic_code,semantic_detail,details,unparsed
    access=q.u2();name=cn(q.u2());supidx=q.u2();sup=cn(supidx) if supidx else None
    interfaces=[cn(q.u2()) for unused in range(q.u2())]
    fields=[];field_attribute_details={};unparsed_attributes=[]
    for unused in range(q.u2()):
        a=q.u2();n=utf(q.u2());desc=utf(q.u2());an,src,code,semantic,semantic_detail,field_details,field_unparsed=attrs()
        field_key=n+unshade(desc)
        field_attribute_details[field_key]=field_details
        unparsed_attributes.extend(field_unparsed)
        fields.append((a,n,desc,tuple(sorted(an))))
    methods=[];codes={};semantic_codes={};semantic_details={};method_attribute_details={}
    for unused in range(q.u2()):
        a=q.u2();n=utf(q.u2());desc=utf(q.u2());an,src,code,semantic,detail,method_details,method_unparsed=attrs()
        methods.append((a,n,desc,tuple(sorted(an))))
        normalized_method_key=n+unshade(desc)
        unparsed_attributes.extend(method_unparsed)
        if code is not None:codes[normalized_method_key]=code
        method_attribute_details[normalized_method_key]=method_details
        if semantic is not None:
            semantic_codes[normalized_method_key]=semantic
            semantic_details[normalized_method_key]=detail
    ca,source,unused,semantic_unused,semantic_detail_unused,class_attribute_details,class_unparsed=attrs();unparsed_attributes.extend(class_unparsed);ck(q.i==len(b),"class tail")
    api={"minor":minor,"major":major,"access":access,"name":name,"super":sup,"interfaces":interfaces,"fields":sorted(fields),"methods":sorted(methods),"classAttributes":sorted(ca),"sourceFile":source}
    utf8_values=sorted({entry[1] for entry in cp if entry and entry[0]==1})
    class_names=sorted({utf(entry[1]) for entry in cp if entry and entry[0]==7})
    normalized_api=normalize(api)
    return {"structure":sha(json.dumps(api,sort_keys=True).encode()),"normalizedStructure":sha(json.dumps(normalized_api,sort_keys=True).encode()),"structureDetails":api,"classAttributeDetails":class_attribute_details,"fieldAttributeDetails":field_attribute_details,"methodAttributeDetails":method_attribute_details,"unparsedAttributeNames":sorted(unparsed_attributes),"utf8Values":utf8_values,"normalizedUtf8Values":sorted({unshade(x) for x in utf8_values}),"classNames":class_names,"normalizedClassNames":sorted({unshade(x) for x in class_names}),"major":major,"minor":minor,"codes":codes,"semanticCodes":semantic_codes,"semanticDetails":semantic_details,"methodAttributeDetails":method_attribute_details,"methods":len(methods),"constantPoolCount":count,"classBytes":len(b)}
def jar_classes(raw,prefix=None):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        ck(z.testzip() is None,"jar CRC")
        result={}
        for x in z.infolist():
            if x.is_dir() or not x.filename.endswith(".class"):continue
            if prefix and not x.filename.startswith(prefix):continue
            result[x.filename]=z.read(x)
        return result,z.read("META-INF/MANIFEST.MF").decode("utf-8","replace") if "META-INF/MANIFEST.MF" in z.namelist() else ""
result={"schema":"ISSUE29_KOTLIN_CLASSFILE_DIFF/4","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"downloads":{}}
try:
    archive=root/"compiler.zip";result["downloads"]["compiler"]=fetch([COMPILER_URL],archive,80024303,COMPILER_SHA,secs=180,retry_max=30);ck(archive.stat().st_size==80024303,"compiler size pin")
    maven={}
    for k,meta in CANDIDATES.items():
        urls=[base+meta["path"] for base in MAVEN_MIRRORS]
        path=root/(k+".jar")
        result["downloads"][k]=fetch(urls,path,16*1024**2,meta["sha256"])
        maven[k]=path.read_bytes()
    reports=[];javap_reports=[]
    with zipfile.ZipFile(archive) as outer:
        for label,distpath,candidate,prefix in PAIRS:
            info=next(x for x in outer.infolist() if x.filename==distpath)
            distraw=outer.read(info)
            left,_=jar_classes(distraw,prefix)
            right,_=jar_classes(maven[candidate],prefix)
            common=sorted(set(left)&set(right));onlyleft=sorted(set(left)-set(right));onlyright=sorted(set(right)-set(left))
            samebytes=sum(left[k]==right[k] for k in common);sameapi=0;codematch=0;codediff=0;majors={};cp_counts={};samecp=0
            normalized_api_same=0;raw_utf8_same=0;normalized_utf8_same=0;raw_class_refs_same=0;normalized_class_refs_same=0;classes_with_relocated_refs=0;semantic_code_same=0;semantic_code_diff=0;semantic_code_pairs=0;semantic_code_unmatched=0;semantic_residual_details=[];semantic_unmatched_samples=[]
            class_attr_value_same=0;field_attr_value_same=0;method_attr_value_same=0;all_attr_value_same=0;unparsed_dist=collections.Counter();unparsed_maven=collections.Counter();attribute_difference_samples=[]
            examples=[];normalization_samples=[];normalization_residuals=[];semantic_normalized_samples=[];semantic_residual_samples=[];utf8_residual_samples=[];class_ref_residual_samples=[]
            for name in common:
                a=parse(left[name]);b=parse(right[name]);sameapi+=a["structure"]==b["structure"]
                normalized_api_same+=a["normalizedStructure"]==b["normalizedStructure"]
                raw_utf8_same+=a["utf8Values"]==b["utf8Values"]
                normalized_utf8_same+=a["normalizedUtf8Values"]==b["normalizedUtf8Values"]
                raw_class_refs_same+=a["classNames"]==b["classNames"]
                normalized_class_refs_same+=a["normalizedClassNames"]==b["normalizedClassNames"]
                class_attrs_equal=a["classAttributeDetails"]==b["classAttributeDetails"]
                field_attrs_equal=a["fieldAttributeDetails"]==b["fieldAttributeDetails"]
                method_attrs_equal=a["methodAttributeDetails"]==b["methodAttributeDetails"]
                class_attr_value_same+=class_attrs_equal
                field_attr_value_same+=field_attrs_equal
                method_attr_value_same+=method_attrs_equal
                all_attr_value_same+=class_attrs_equal and field_attrs_equal and method_attrs_equal
                unparsed_dist.update(a["unparsedAttributeNames"]);unparsed_maven.update(b["unparsedAttributeNames"])
                if not (class_attrs_equal and field_attrs_equal and method_attrs_equal) and len(attribute_difference_samples)<12:
                    differing_fields=sorted(set(a["fieldAttributeDetails"])|set(b["fieldAttributeDetails"]))
                    differing_methods=sorted(set(a["methodAttributeDetails"])|set(b["methodAttributeDetails"]))
                    differing_field_values=[k for k in differing_fields if a["fieldAttributeDetails"].get(k)!=b["fieldAttributeDetails"].get(k)]
                    differing_method_values=[k for k in differing_methods if a["methodAttributeDetails"].get(k)!=b["methodAttributeDetails"].get(k)]
                    attribute_difference_samples.append({"class":name,"classAttributesEqual":class_attrs_equal,"distributionClassAttributeDetails":a["classAttributeDetails"] if not class_attrs_equal else None,"mavenClassAttributeDetails":b["classAttributeDetails"] if not class_attrs_equal else None,"fieldAttributeDifferences":[{"field":k,"distribution":a["fieldAttributeDetails"].get(k),"maven":b["fieldAttributeDetails"].get(k)} for k in differing_field_values[:4]],"methodAttributeDifferences":[{"method":k,"distribution":a["methodAttributeDetails"].get(k),"maven":b["methodAttributeDetails"].get(k)} for k in differing_method_values[:4]],"distributionUnparsed":a["unparsedAttributeNames"],"mavenUnparsed":b["unparsedAttributeNames"]})
                if a["normalizedUtf8Values"]!=b["normalizedUtf8Values"] and len(utf8_residual_samples)<20:
                    method_attr_diffs=[]
                    for method_attr_key in sorted(set(a["methodAttributeDetails"])|set(b["methodAttributeDetails"])):
                        if a["methodAttributeDetails"].get(method_attr_key)!=b["methodAttributeDetails"].get(method_attr_key):
                            method_attr_diffs.append({"method":method_attr_key,"distribution":a["methodAttributeDetails"].get(method_attr_key),"maven":b["methodAttributeDetails"].get(method_attr_key)})
                    utf8_residual_samples.append({"class":name,"distributionOnly":sorted(set(a["normalizedUtf8Values"])-set(b["normalizedUtf8Values"]))[:30],"mavenOnly":sorted(set(b["normalizedUtf8Values"])-set(a["normalizedUtf8Values"]))[:30],"distributionClassAttributes":a["structureDetails"]["classAttributes"],"mavenClassAttributes":b["structureDetails"]["classAttributes"],"distributionSourceFile":a["structureDetails"]["sourceFile"],"mavenSourceFile":b["structureDetails"]["sourceFile"],"distributionAttributeDetails":a["classAttributeDetails"],"mavenAttributeDetails":b["classAttributeDetails"],"methodAttributeDifferences":method_attr_diffs[:20]})
                if a["normalizedClassNames"]!=b["normalizedClassNames"] and len(class_ref_residual_samples)<20:
                    class_ref_residual_samples.append({"class":name,"distributionOnly":sorted(set(a["normalizedClassNames"])-set(b["normalizedClassNames"]))[:30],"mavenOnly":sorted(set(b["normalizedClassNames"])-set(a["normalizedClassNames"]))[:30],"distributionClassAttributes":a["structureDetails"]["classAttributes"],"mavenClassAttributes":b["structureDetails"]["classAttributes"],"distributionAttributeDetails":a["classAttributeDetails"],"mavenAttributeDetails":b["classAttributeDetails"]})
                has_relocated_ref=any(value.startswith(RELOCATED_PREFIXES) for value in b["classNames"])
                classes_with_relocated_refs+=has_relocated_ref
                if len(normalization_samples)<12 and a["classNames"]!=b["classNames"] and a["normalizedClassNames"]==b["normalizedClassNames"]:
                    normalization_samples.append({"class":name,"distributionOnlyRefs":sorted(set(a["classNames"])-set(b["classNames"]))[:12],"mavenOnlyRefs":sorted(set(b["classNames"])-set(a["classNames"]))[:12]})
                if len(normalization_residuals)<8 and a["normalizedStructure"]!=b["normalizedStructure"]:
                    normalization_residuals.append({"class":name,"distributionConstantPoolCount":a["constantPoolCount"],"mavenConstantPoolCount":b["constantPoolCount"]})
                key="{}/{}".format(a["major"],b["major"]);majors[key]=majors.get(key,0)+1
                cp_key="{}/{}".format(a["constantPoolCount"],b["constantPoolCount"]);cp_counts[cp_key]=cp_counts.get(cp_key,0)+1
                samecp+=a["constantPoolCount"]==b["constantPoolCount"]
                keys=set(a["codes"])&set(b["codes"])
                codematch+=sum(a["codes"][x]==b["codes"][x] for x in keys)
                codediff+=sum(a["codes"][x]!=b["codes"][x] for x in keys)+len(set(a["codes"])^set(b["codes"]))
                semantic_keys=set(a["semanticCodes"])&set(b["semanticCodes"])
                semantic_code_pairs+=len(semantic_keys)
                for method_key in sorted(semantic_keys):
                    semantic_equal=a["semanticCodes"][method_key]==b["semanticCodes"][method_key]
                    raw_equal=a["codes"].get(method_key)==b["codes"].get(method_key)
                    semantic_code_same+=semantic_equal
                    semantic_code_diff+=not semantic_equal
                    if not raw_equal and semantic_equal and len(semantic_normalized_samples)<12:
                        semantic_normalized_samples.append({"class":name,"method":method_key})
                    if not semantic_equal and len(semantic_residual_samples)<12:
                        semantic_residual_samples.append({"class":name,"method":method_key,"rawCodeEqual":raw_equal})
                semantic_code_unmatched+=len(set(a["semanticCodes"])^set(b["semanticCodes"]))
                semantic_code_diff+=len(set(a["semanticCodes"])^set(b["semanticCodes"]))
                for method_key in sorted(semantic_keys):
                    if a["semanticCodes"][method_key]!=b["semanticCodes"][method_key] and len(semantic_residual_details)<100:
                        left_detail=a["semanticDetails"][method_key];right_detail=b["semanticDetails"][method_key]
                        first=None
                        left_ins=left_detail["instructions"];right_ins=right_detail["instructions"]
                        for instruction_index in range(min(len(left_ins),len(right_ins))):
                            if left_ins[instruction_index]!=right_ins[instruction_index]:
                                first={"index":instruction_index,"distribution":left_ins[instruction_index],"maven":right_ins[instruction_index]}
                                break
                        if first is None and len(left_ins)!=len(right_ins):
                            first={"index":min(len(left_ins),len(right_ins)),"distribution":"<END>" if len(left_ins)<=len(right_ins) else left_ins[min(len(left_ins),len(right_ins))],"maven":"<END>" if len(right_ins)<=len(left_ins) else right_ins[min(len(left_ins),len(right_ins))]}
                        semantic_residual_details.append({"class":name,"method":method_key,"distributionInstructionCount":len(left_ins),"mavenInstructionCount":len(right_ins),"distributionMaxStack":left_detail["maxStack"],"mavenMaxStack":right_detail["maxStack"],"distributionMaxLocals":left_detail["maxLocals"],"mavenMaxLocals":right_detail["maxLocals"],"exceptionTablesEqual":left_detail["exceptions"]==right_detail["exceptions"],"firstInstructionDifference":first,"distributionInvokeDynamicCount":sum(x["opcode"]==0xba for x in left_ins),"mavenInvokeDynamicCount":sum(x["opcode"]==0xba for x in right_ins)})
                for method_key in sorted(set(a["semanticCodes"])^set(b["semanticCodes"])):
                    if len(semantic_unmatched_samples)<40:
                        semantic_unmatched_samples.append({"class":name,"method":method_key,"presentIn":"distribution" if method_key in a["semanticCodes"] else "maven"})
                if len(examples)<8 and a["structure"]!=b["structure"]:examples.append({"class":name,"distributionMajor":a["major"],"mavenMajor":b["major"],"distributionMethods":a["methods"],"mavenMethods":b["methods"],"distributionConstantPoolCount":a["constantPoolCount"],"mavenConstantPoolCount":b["constantPoolCount"]})
            residual_names=sorted({item["class"] for item in utf8_residual_samples+class_ref_residual_samples})
            for class_name in residual_names:
                if shutil.which("javap") is None:
                    javap_reports.append({"pair":label,"class":class_name,"status":"JAVAP_UNAVAILABLE"})
                    continue
                safe_name=class_name.replace("/","_").replace("$","_")
                for source,raw in (("distribution",left[class_name]),("maven",right[class_name])):
                    class_path=root/"javap"/label/source/class_name
                    class_path.parent.mkdir(parents=True,exist_ok=True)
                    class_path.write_bytes(raw)
                    proc=subprocess.run(["javap","-v","-p",str(class_path)],capture_output=True,text=True,timeout=30)
                    report_name="{}__{}__{}.javap.txt".format(label,safe_name,source)
                    report_path=out/report_name
                    report_path.write_text(proc.stdout+proc.stderr,encoding="utf-8")
                    javap_reports.append({"pair":label,"class":class_name,"source":source,"status":"OK" if proc.returncode==0 else "JAVAP_ERROR","exitCode":proc.returncode,"file":report_name,"bytes":report_path.stat().st_size,"sha256":sha(report_path.read_bytes())})
            reports.append({"pair":label,"distributionJar":distpath,"distributionJarSha256":sha(distraw),"mavenArtifact":candidate,"distributionClassCount":len(left),"mavenClassCount":len(right),"commonClasses":len(common),"distributionOnlyClasses":onlyleft,"mavenOnlyClasses":onlyright,"byteIdenticalClasses":samebytes,"structureIdenticalClasses":sameapi,"structureDifferentClasses":len(common)-sameapi,"normalizedStructureIdenticalClasses":normalized_api_same,"rawUtf8SetIdenticalClasses":raw_utf8_same,"normalizedUtf8SetIdenticalClasses":normalized_utf8_same,"rawClassReferenceSetIdenticalClasses":raw_class_refs_same,"normalizedClassReferenceSetIdenticalClasses":normalized_class_refs_same,"classAttributeValueIdenticalClasses":class_attr_value_same,"fieldAttributeValueIdenticalClasses":field_attr_value_same,"methodAttributeValueIdenticalClasses":method_attr_value_same,"allParsedAttributeValueIdenticalClasses":all_attr_value_same,"unparsedAttributeCountsDistribution":dict(sorted(unparsed_dist.items())),"unparsedAttributeCountsMaven":dict(sorted(unparsed_maven.items())),"attributeValueDifferenceSamples":attribute_difference_samples,"mavenClassesWithRelocatedClassReferences":classes_with_relocated_refs,"relocationNormalizationSamples":normalization_samples,"normalizationResidualSamples":normalization_residuals,"normalizedUtf8ResidualSamples":utf8_residual_samples,"normalizedClassReferenceResidualSamples":class_ref_residual_samples,"identicalMethodCodeBodies":codematch,"differentOrUnmatchedMethodCodeBodies":codediff,"semanticInstructionComparedMethodBodies":semantic_code_pairs,"semanticInstructionIdenticalMethodBodies":semantic_code_same,"semanticInstructionDifferentOrUnmatchedMethodBodies":semantic_code_diff,"semanticInstructionDifferentMethodBodies":semantic_code_diff-semantic_code_unmatched,"semanticInstructionUnmatchedMethodBodies":semantic_code_unmatched,"semanticNormalizedCodeSamples":semantic_normalized_samples,"semanticResidualCodeSamples":semantic_residual_samples,"semanticResidualDetails":semantic_residual_details,"semanticUnmatchedSamples":semantic_unmatched_samples,"equalConstantPoolCountClasses":samecp,"constantPoolCountPairs":cp_counts,"classMajorVersionPairs":majors,"structureDifferenceSamples":examples,"mavenJarSha256":CANDIDATES[candidate]["sha256"]})
    result["pairs"]=reports;result["javapReports"]=javap_reports;result["status"]="CLASSFILE_STRUCTURE_CAPTURED_NOT_ADMITTED"
except Exception as exc:
    result["status"]="NOT_ACCEPTED"
    result["failure"]={"type":type(exc).__name__,"message":str(exc)[:2000]}
    raise
finally:
    put("classfile-diff.json",result)
