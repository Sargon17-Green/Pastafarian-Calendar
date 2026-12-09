#!/usr/bin/env python3
"""原生执行后才使用：严格比对完整收据，绝不以退出码单独验收。"""
import json
import re
import sys
from pathlib import Path
def verify(model, log, time_log, exit_code):
    assert exit_code == 0, exit_code
    lines=log.splitlines()
    def records(tag):
        return [x.split()[1:] for x in lines if x.split() and x.split()[0]==tag]
    def numeric(tag):
        return [[int(v) for v in row] for row in records(tag)]
    def one(tag, expected=None):
        rows=numeric(tag)
        assert len(rows)==1,(tag,rows)
        if expected is not None: assert rows[0]==expected,(tag,rows)
        return rows[0]
    assert not records("QA_FAIL") and not records("QA_SERVICE_ERROR")
    one("QA_BASE",[1]); one("QA_BEGIN",[47,5778,2]); one("QA_STATUS",[0])
    assert numeric("QA_ROW")==model["row_receipts"]
    one("QA_BUILD_COMPLETE",[model["cells"],model["chunks"]+1])
    bp,=one("QA_BUILD_PEAK"); bl,=one("QA_BUILD_LIVE")
    tb,=one("QA_TRAVERSE_BASE"); tp,=one("QA_TRAVERSE_PEAK")
    assert 1<=bl==tb<=bp<=2000000 and tb<=tp<=2000000
    one("QA_RETURN_LIVE",[1]); one("QA_FINAL_LIVE",[0]); one("QA_FINAL_ARENA",[0])
    assert records("QA_INPUT_PRESERVED")==[[]] and records("QA_COMPLETE")==[[]]
    assert numeric("QA_WORD")==[[i,v] for i,v in enumerate(model["word"],1)]
    reads=records("CACHE_READ")
    assert reads, "未遍历缓存"
    last_pos=0
    slots={1:0,2:0}
    for row in reads:
        assert len(row)==8 and row[0]=="U",row
        k,pos,candidate,active,idx,slot,chunks=map(int,row[1:])
        assert 1<=k<=47 and last_pos<=pos<=5778 and 1<=candidate<=47
        assert slot in slots and 1<=idx<=len(model["row_counts"][str(k)])
        assert chunks==model["row_counts"][str(k)][idx-1],row
        assert idx==(active+1 if candidate>k and slot==1 else active),row
        last_pos=pos
        slots[slot]+=1
    assert slots[1]>0 and slots[2]>0, slots
    memory={}
    for row in records("QA_MEMORY"):
        assert len(row)==5 and row[0] not in memory
        v,r,vp,rp=map(int,row[1:])
        assert 0<v<=vp<=805306368 and 0<r<=rp<=805306368
        memory[row[0]]=[v,r,vp,rp]
    assert set(memory)=={"BASE","RETURN","FINAL"}
    assert memory["FINAL"][2]>=memory["RETURN"][2]>=memory["BASE"][2]
    assert memory["FINAL"][3]>=memory["RETURN"][3]>=memory["BASE"][3]
    rss=int(re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)",time_log)[1])
    user=float(re.search(r"User time \(seconds\):\s*([\d.]+)",time_log)[1])
    system=float(re.search(r"System time \(seconds\):\s*([\d.]+)",time_log)[1])
    elapsed=re.search(r"Elapsed \(wall clock\) time \(h:mm:ss or m:ss\):\s*([\d:.]+)",time_log)[1]
    wall=0
    for part in elapsed.split(":"): wall=60*wall+float(part)
    assert 0<rss*1024<=805306368 and 0<=user+system<=55 and 0<=wall<=85
    assert re.search(r"Exit status:\s*0(?:\n|$)",time_log)
    return {"status":"PASS","scope":"单一最大合法几何排名2","build_peak":bp,
            "traversal_peak":tp,"peak":max(bp,tp),"reads_by_slot":slots,
            "memory":memory,"max_rss_kib":rss,"cpu":user+system,"wall":wall,
            "full_domain_accepted":False}
if __name__=="__main__":
    model,log,timing,code=map(Path,sys.argv[1:])
    print(json.dumps(verify(json.loads(model.read_text()),log.read_text(),
                            timing.read_text(),int(code.read_text())),ensure_ascii=False))
