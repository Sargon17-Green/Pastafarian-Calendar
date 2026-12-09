#!/usr/bin/env python3
"""数学模型：独立精确组合数与服务级操作数长度；不执行原生。"""
import bisect
import collections
import json
import math
from pathlib import Path
P=[10**(9*i) for i in range(1076)]
def chunks(x):
    return bisect.bisect_right(P,x) if x else 0
def analyze(lengths, prefix=False, snapshots=False):
    v=[1]*(sum(lengths)-len(lengths)+1)
    stats={}
    receipts=[]
    total={}
    def add(op,a,b=0,out=0,mul=0):
        t=stats.setdefault(op,[0]*5)
        for i,x in enumerate((1,a,b,out,mul)):t[i]+=x
    def emit(phase,k,pos,complete):
        if complete or snapshots:
            receipts.append([phase,k,pos,complete,{op:t[:] for op,t in stats.items()}])
        if complete:
            for op,t in stats.items():
                u=total.setdefault(op,[0]*5)
                for i,x in enumerate(t):u[i]+=x
    for _ in v:add("COPY",1,out=1)
    emit(1,0,len(v)+1,1)
    rows=[]
    cells=packed=0
    for k in range(len(lengths),0,-1):
        n=lengths[k-1]
        old=len(v)
        stats={}
        for x in v:add("EXPORT-CHUNKS",chunks(x))
        emit(2,k,old,1)
        cells+=old;packed+=sum(chunks(x) for x in v)
        rows.append([k,old,cells,packed+1])
        stats={}
        add("COPY",1,out=1)
        acc=0; prevc=1; out=[]
        for s,x in enumerate(v[n-1:]):
            coef=math.comb(n+s-2,s)
            cc=chunks(coef)
            if s:
                pc=chunks(prevc); tmp=chunks(prevc*(n+s-2))
                add("MUL-SMALL-N",pc,out=tmp);add("FREE-A",pc)
                add("DIV-SMALL-N",tmp,out=cc);add("FREE-A",tmp)
            xc=chunks(x); prod=coef*x; pp=chunks(prod)
            add("MUL",cc,xc,pp,cc*xc)
            if s:
                add("ADD",chunks(acc),pp,chunks(acc+prod));add("FREE-A",pp)
            acc+=prod
            add("FREE-A",chunks(v[s]))
            out.append(acc);prevc=coef
            if (s+1)%128==0 and snapshots:emit(3,k,s+1,0)
            if prefix and k==46 and s==127:
                return {"receipts":receipts,"rows":rows,"prefix_stop":[46,128]}
        add("FREE-A",chunks(prevc))
        for x in v[len(out):]:add("FREE-A",chunks(x))
        emit(3,k,len(out),1)
        v=out
    assert len(v)==1 and v[0]>2
    word=[k for k,n in enumerate(lengths,1) for _ in range(n)]
    i=len(word)-2
    while word[i]>=word[i+1]:i-=1
    j=len(word)-1
    while word[j]<=word[i]:j-=1
    word[i],word[j]=word[j],word[i]
    word[i+1:]=reversed(word[i+1:])
    assert all(word.index(k)<word.index(k+1) and word[::-1].index(k)>word[::-1].index(k+1) for k in range(1,len(lengths)))
    return {"receipts":receipts,"rows":rows,"total":total,"word":word}
small=analyze([84]*3,snapshots=True)
prefix=analyze([123]*46+[120],prefix=True,snapshots=True)
full=analyze([123]*46+[120])
assert full["rows"][-1][2:]==[137660,49425124]
assert prefix["rows"]==full["rows"][:2]
assert prefix["prefix_stop"]==[46,128]
assert full["total"]["MUL"][0]==131929
result={"SMALL":small,"PREFIX":prefix,"full_static":full["total"],"full_rows":full["rows"],"native_executed":False}
Path("diagnostic-model.json").write_text(json.dumps(result,separators=(",",":"))+"\n")
print(json.dumps({"full_static":full["total"],"prefix_rows":prefix["rows"],"prefix_receipts":len(prefix["receipts"]),"small_receipts":len(small["receipts"]),"native_executed":False},ensure_ascii=False))
