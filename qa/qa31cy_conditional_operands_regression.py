#!/usr/bin/env python3
"""Independent finite receipt fixtures; not Native, lineage or corpus proof."""
import copy, gzip, hashlib, json, tempfile
from collections import Counter
from pathlib import Path
import qa31cy_independent_telemetry_core as core
from qa31cy_fixed_successor_regression import ip, audit as legacy_audit
from qa31cy_conditional_operands import verify_frame, verify_direct, SCHEMA


def audit(raw, rows):
    old=core.PIN
    core.PIN=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    try:
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"trace.gz"
            path.write_bytes(gzip.compress(b"".join(json.dumps(r).encode()+b"\n" for r in rows),mtime=0))
            receipt=dict(schema=SCHEMA,source=core.PIN,runtime=core.RUNTIME,head="synthetic-only",
                         stage1_accepted=False,family="geometry",opposite=False,gate=[],
                         trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                         ticks=len(rows),event_counts=dict(Counter(e[0] for r in rows for e in r[3])))
            return core.audit(raw,path,receipt,"synthetic-only")
    finally:
        core.PIN=old


def post_dispatch_walk_cases():
    def state(v):
        return [tuple(v[0]), tuple(v[1]), tuple(v[2]), *v[3:]]
    def walk(mem, p, d, lo, hi):
        return (p[0] + d[0], p[1] + d[1])
    def need(ok, message):
        if not ok:
            raise ValueError(message)

    pre_raw = [[951, 1335], [-1, 0], [0, 0], False, False, False]
    pre = state(pre_raw)
    returned = [[951, 1335], [0, -1], [0, 0], False, False, False]
    post = state([[951, 1334], [0, -1], [0, 0], False, False, False])
    gate = ["gate", [951, 1335], pre_raw, False, [1, -1], [1, -1]]
    start = ["command", "|", pre_raw, [1, -1], 1, None]
    end = ["return", "|", returned, [1], 1, None]
    scan = ["scanwhile", [951, 1334], [0, -1], 32,
            [[0, 0], [1530, 2014], True], [951, 1334]]
    bounds = [[0, 0], [1530, 2014], True]

    verify_direct(pre, ord("|"), [gate, start, end, scan], post, {}, bounds, state, walk, need)
    verify_direct(pre, ord("|"), [start, end, scan], post, {}, bounds, state, walk, need)
    verify_direct(pre, ord("|"), [gate, start, end], post, {}, bounds, state, walk, need)

    bad_cases = []
    bad = copy.deepcopy(scan); bad[0] = "get"; bad_cases.append([gate, start, end, bad])
    bad = copy.deepcopy(scan); bad[1] = [951, 1333]; bad_cases.append([gate, start, end, bad])
    bad = copy.deepcopy(scan); bad[2] = [1, 0]; bad_cases.append([gate, start, end, bad])
    bad_cases.append([gate, start, end, scan, copy.deepcopy(scan)])
    rejected = 0
    for events in bad_cases:
        try:
            verify_direct(pre, ord("|"), events, post, {}, bounds, state, walk, need)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError("hostile post-dispatch walk survived")
    return 3, rejected


def main():
    # Expected direction and residual stack are fixed fixture values, not
    # computed by the implementation under test. x/y use downward-positive axes.
    E,W,S,N=(1,0),(-1,0),(0,1),(0,-1)
    endpoints={E:(1,0),W:(2,0),S:(0,1),N:(0,2)}
    cases=[("_",[],E,[]),("_",[9,0],E,[9]),("_",[9,-1],W,[9]),
           ("|",[],S,[]),("|",[9,0],S,[9]),("|",[9,-2],N,[9]),
           ("w",[],E,[]),("w",[3],N,[]),("w",[-3],S,[]),
           ("w",[9,2,5],N,[9]),("w",[9,5,2],S,[9]),("w",[9,2,2],E,[9])]
    positive=rejected=legacy_survived=0
    for op,stack,d,remaining in cases:
        raw=(op+"@@\n@@@\n@@@\n").encode()
        pre=ip(0); ret=ip(0,d=d); target=ip(*endpoints[d],d=d)
        events=[["command",op,pre,list(stack),1,None],["return",op,ret,list(remaining),1,None]]
        rows=[[1,pre,ord(op),events,target],[2,target,64,[],None]]
        assert audit(raw,rows)["conditional_frames"]==1
        positive+=1
        wrong=next(x for x in ({"_":(E,W),"|":(S,N),"w":(E,N,S)}[op]) if x!=d)
        wrongtarget=ip(*endpoints[wrong],d=wrong)
        legacy_audit(raw,[[1,pre,ord(op),[],wrongtarget],[2,wrongtarget,64,[],None]])
        legacy_survived+=1
        variants=[]
        bad=copy.deepcopy(rows);bad[0][3][1][2][1]=list(wrong);bad[0][4]=wrongtarget;bad[1][1]=wrongtarget;variants.append(bad)
        bad=copy.deepcopy(rows);bad[0][3][1][3].append(999);variants.append(bad)
        bad=copy.deepcopy(rows);bad[0][3][1][4]=2;variants.append(bad)
        bad=copy.deepcopy(rows);bad[0][3]=[];variants.append(bad)
        bad=copy.deepcopy(rows);bad[0][3][0][2]=ip(1);bad[0][3][1][2]=ip(1,d=d);variants.append(bad)
        bad=copy.deepcopy(rows);bad[0][3][0][3].append(True);variants.append(bad)
        bad=copy.deepcopy(rows);bad[0][3]=bad[0][3]*2;variants.append(bad)
        bad=copy.deepcopy(rows);bad[0][3].pop();variants.append(bad)
        for bad in variants:
            try: audit(raw,bad)
            except ValueError: rejected+=1
            else: raise AssertionError("conditional forgery survived: "+op)
    queue_cases=[("_",[0,7],E,[7]),("_",[-3,7],W,[7]),("|",[0,7],S,[7]),
                 ("|",[-3,7],N,[7]),("w",[5,2,9],N,[9]),("w",[2,5,9],S,[9]),
                 ("w",[2,2,9],E,[9]),("w",[4],N,[]),("w",[-4],S,[]),("w",[],E,[])]
    qp=qr=0
    for op,stack,d,remaining in queue_cases:
        pre=ip(0,q=True); ret=ip(0,d=d,q=True)
        start=["command",op,pre,stack,1,None];end=["return",op,ret,remaining,1,None]
        verify_frame(op,start,end,[],core.state,core.need);qp+=1
        bad=copy.deepcopy(end);bad[3].append(999)
        try:verify_frame(op,start,bad,[],core.state,core.need)
        except ValueError:qr+=1
        else:raise AssertionError("queue forgery survived")
    walk_positive, walk_rejected = post_dispatch_walk_cases()
    print(json.dumps(dict(integrated_positive=positive,integrated_hostile_rejected=rejected,
                          legacy_geometry_wrong_direction_survived=legacy_survived,
                          queue_local_positive=qp,queue_local_hostile_rejected=qr,
                          post_dispatch_walk_positive=walk_positive,
                          post_dispatch_walk_hostile_rejected=walk_rejected,
                          stage1_accepted=False)))


if __name__=="__main__": main()
