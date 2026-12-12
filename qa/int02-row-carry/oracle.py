"""用 Python 整数乘积独立判定每个基数块、输入所有权、登记量与清理收据。"""
from hashlib import sha256
from pathlib import Path
from random import Random
import json
import sys

if not __debug__:
    raise SystemExit("禁止关闭断言")
P = Path("proof")
B = 10**9

def limbs(x):
    a = []
    x = abs(x)
    while x:
        x, digit = divmod(x, B)
        a.append(digit)
    return a[::-1]

def cases(traced):
    rng = Random(20261212)
    def number(n):
        return rng.randrange(B**(n-1), B**n)
    if traced:
        yield 1, 0, B**1025-2
        for n in (1023,1024,1025,1074):
            x, y = number(n), -(B**3-18)
            yield 0,x,y
            yield 1,y,x
        return
    basic = (0,1,-1,B-1,1-B,B,-B,B+1,-B-1,B**3-1,-(B**7+1))
    for mode in (0,1):
        for a in basic:
            for b in basic:
                yield mode,a,b
    for i in range(96):
        m,n = rng.randrange(1,58),rng.randrange(1,71)
        yield i%2,number(m)*(-1 if i%4<2 else 1),number(n)*(-1 if i%8<4 else 1)
    for n in (1023,1024,1025,1074):
        for i,(a,b) in enumerate(((B**n-1, B**29-1), (number(n),-number(31)),
                                 (1-B**(n-1),-1), (B**(n-1),B))):
            yield i%2,a,b
            yield 1-i%2,b,a
    # 最大快速数组长度。最后一例的预期输出仅 2047 块。
    yield 0,B**1024-1,B**1024-1
    yield 1,1-B**1024,number(1024)
    yield 1,B**1023,-B**1023

def samples(traced):
    lines, rows, sizes = [], [], []
    def value(tag,x,digits):
        rows.append([tag,(x>0)-(x<0),len(digits)])
        rows.extend([[d] for d in digits])
    for i,(mode,a,b) in enumerate(cases(traced),1):
        z = a*b
        da,db,dz = map(limbs,(a,b,z))
        m,n,k = map(len,(da,db,dz))
        assert max(m,n)<=1074 and k<=2048
        path = 0 if not z else (1 if max(m,n)<=1024 else 2)
        lines.append(str(mode))
        for x,d in ((a,da),(b,db)):
            lines += ["-" if x<0 else "+" if x else "0", f"{len(d):09d}"]
            lines.extend(f"{j:09d}" for j in d)
        rows.append(["CASE",i,mode])
        if traced and path:
            rows.append(["PATH",path])
        value("R",z,dz)
        def counts(chunks,handles):
            arena = handles*mode
            rows.extend([["LIVE",chunks+arena],["ARENA",arena],["CHUNKS",chunks],["PEAK",None]])
        held = int(a!=0)+int(b!=0)
        counts(m+n+k,held+int(z!=0))
        value("A",a,da)
        value("B",b,db)
        counts(m+n,held)
        counts(0,0)
        counts(0,0)
        sizes.append((m,n,k,path))
    rows.append(["DONE",len(sizes)])
    return ("\n".join(lines+["E"])+"\n").encode(),rows,sizes

def parse(log):
    rows = []
    for line in log.splitlines():
        w = line.split()
        assert w
        if len(w)==1:
            rows.append([int(w[0])])
        else:
            rows.append([w[0],*map(int,w[1:])])
    return rows

def check(rows,expected):
    assert len(rows)==len(expected)
    peak = maximum = 0
    for i,(actual,exp) in enumerate(zip(rows,expected)):
        if exp[0]=="PEAK":
            assert actual[0]=="PEAK" and len(actual)==2 and live<=actual[1]<=2000000
            if peak:
                assert actual[1]==peak
            peak=actual[1]
            maximum=max(maximum,peak)
        else:
            assert actual==exp,(i,actual,exp)
            if exp[0]=="LIVE":
                live=exp[1]
            if exp[0]=="CASE":
                peak=0
    return maximum

def selftest():
    for traced in (False,True):
        data,expected,sizes=samples(traced)
        good=[[r[0],6000] if r[0]=="PEAK" else r for r in expected]
        assert check(good,expected)==6000
        bad=[good[:-1],good+[good[-1]],good[::-1]]
        for tag in ("CASE","R","A","B","LIVE","CHUNKS","ARENA","PEAK","DONE",*(["PATH"] if traced else [])):
            j=next(i for i,r in enumerate(good) if r[0]==tag)
            bad.append(good[:j]+[[tag,*good[j][1:-1],2000001]]+good[j+1:])
        j=next(i for i,r in enumerate(good) if len(r)==1)
        bad.append(good[:j]+[[good[j][0]+1]]+good[j+1:])
        for invalid in bad:
            try:
                check(invalid,expected)
            except AssertionError:
                continue
            raise AssertionError("损坏的收据通过了验证")
        key = "switch" if traced else "signed"
        (P/(key+".in")).write_bytes(data)
        digest=sha256(json.dumps(expected,separators=(",",":")).encode()).hexdigest()
        (P/(key+".expected")).write_text(digest+"\n")
        print(key,len(sizes),len(bad),sha256(data).hexdigest(),digest)

def verify(key):
    from check import resources
    traced=key=="trace"
    data,expected,sizes=samples(traced)
    stem="switch" if traced else "signed"
    assert data==(P/(stem+".in")).read_bytes()
    digest=sha256(json.dumps(expected,separators=(",",":")).encode()).hexdigest()
    assert digest==(P/(stem+".expected")).read_text().strip()
    def read(ext):
        return (P/(key+"."+ext)).read_text()
    assert int(read("exit"))==0 and read("err")==""
    usage=resources(read("time"))
    rows=parse(read("log"))
    for tag,vm,rss,vp,hwm in (rows[0],rows[-2]):
        assert tag=="MEM" and 0<vm<=vp<=805306368 and 0<rss<=hwm<=805306368
    body=rows[1:-2]+rows[-1:]
    peak=check(body,expected)
    stamp=sha256(json.dumps(body,separators=(",",":")).encode()).hexdigest()
    if key=="row":
        assert stamp==json.loads((P/"pool.json").read_text())["stable"]
    stats=dict(cases=len(sizes),zero=sum(z==0 for a,b,z,p in sizes),
        fast=sum(p==1 for a,b,z,p in sizes),cursor=sum(p==2 for a,b,z,p in sizes),
        traced=traced,peak=peak,vpeak=rows[-2][3],stable=stamp,**usage,full_rank_accepted=False)
    print(json.dumps(stats))
    (P/(key+".json")).write_text(json.dumps(stats)+"\n")

if __name__=="__main__":
    if len(sys.argv)==1:
        selftest()
    else:
        assert len(sys.argv)==2 and sys.argv[1] in ("trace","pool","row")
        verify(sys.argv[1])
