#!/usr/bin/env python3
"""只接受完整诊断收据；部分或超时只保留证据，不验收。"""
import json,sys,re
from pathlib import Path
def verify(model,mode,log,timing,exit_code):
    assert exit_code==0
    lines=[x.split() for x in log.splitlines() if x.strip()]
    def rows(tag):return [x[1:] for x in lines if x[0]==tag]
    def ints(tag):return [list(map(int,x)) for x in rows(tag)]
    assert rows("DIAG_MODE")==[[mode]]
    assert not any(rows(x) for x in ("DIAG_SERVICE_ERROR","DIAG_UNKNOWN","QA_FAIL","QA_SERVICE_ERROR"))
    expected=model[mode]["receipts"]
    assert ints("DIAG_PHASE")==[r[:4] for r in expected]
    actual={}
    timings=[]
    for r in rows("DIAG_STAT"):
        assert len(r)==14,r
        key=tuple(map(int,r[:4]));op=r[4]
        values=list(map(int,r[5:]))
        assert op not in actual.setdefault(key,{})
        actual[key][op]=values[:5]
        ns,peak,live,scan=values[5:]
        assert ns>=0 and 0<=live<=peak<=2000000 and scan>=0
        timings.append([*key,op,ns,peak,live,scan])
    assert actual=={tuple(r[:4]):r[4] for r in expected}
    assert ints("DIAG_ROW")==model[mode]["rows"]
    assert ints("QA_STATUS")==[[0 if mode=="SMALL" else 98]]
    assert ints("QA_BASE")==[[1]] and ints("QA_RETURN_LIVE")==[[1]]
    assert ints("QA_FINAL_LIVE")==[[0]] and ints("QA_FINAL_ARENA")==[[0]]
    assert rows("QA_INPUT_PRESERVED")==[[]] and rows("QA_COMPLETE")==[[]]
    if mode=="SMALL":
        assert ints("QA_WORD")==[[i,v] for i,v in enumerate(model[mode]["word"],1)]
        assert not rows("DIAG_PREFIX_STOP")
    else:
        assert ints("DIAG_PREFIX_STOP")==[[46,128]] and not rows("QA_WORD")
    peak,=ints("DIAG_GLOBAL_PEAK");assert 1<=peak[0]<=2000000
    mem={}
    for r in rows("QA_MEMORY"):
        assert len(r)==5 and r[0] not in mem
        v,rss,vp,hwm=map(int,r[1:])
        assert 0<v<=vp<=805306368 and 0<rss<=hwm<=805306368
        mem[r[0]]=[v,rss,vp,hwm]
    assert set(mem)=={"BASE","RETURN","FINAL"}
    assert "Command terminated by signal" not in timing
    rss=int(re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)",timing)[1])
    cpu=sum(float(re.search(t+r" time \(seconds\):\s*([\d.]+)",timing)[1]) for t in ("User","System"))
    wall=0
    for p in re.search(r"Elapsed \(wall clock\) time \(h:mm:ss or m:ss\):\s*([\d:.]+)",timing)[1].split(":"):wall=wall*60+float(p)
    assert 0<rss*1024<=805306368 and 0<=cpu<=55 and 0<=wall<=85
    assert re.search(r"Exit status:\s*0(?:\n|$)",timing)
    return {"status":"PASS","mode":mode,"timings":timings,"max_rss_kib":rss,"cpu":cpu,"wall":wall,"full_rank_accepted":False}
if __name__=="__main__":
    model,mode,log,timing,rc=sys.argv[1:]
    print(json.dumps(verify(json.loads(Path(model).read_text()),mode,Path(log).read_text(),Path(timing).read_text(),int(Path(rc).read_text()))))
