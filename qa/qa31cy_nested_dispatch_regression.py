#!/usr/bin/env python3
"""Synthetic full-stack positive/hostile tests for QA31CY v4 nested dispatch."""
import copy
import os
import sys
sys.path.insert(0,os.path.dirname(__file__))
import qa31cy_scan_dispatch_oracle as oracle

def need(ok,why):
    if not ok:
        raise AssertionError(why)

def make_case(raw,initial_frames,queue=False,invert=False):
    mem={(i,0):ord(c) for i,c in enumerate(raw)}
    bounds=[(0,0),(len(raw)-1,0),True]
    pre=[[0,0],[1,0],[0,0],False,queue,invert]
    state=oracle.State((0,0),(1,0),(0,0),False,queue,invert)
    cells=[oracle.Cell(v,("initial:%d"%i,))
           for i,v in enumerate(initial_frames[-1])]
    model=oracle.Oracle(mem,bounds[0],bounds[1],dirty=bounds[2])
    result=model.k(state,cells,oracle.REGISTERED)
    root_id=1
    root={"id":1,"op":"k","kind":"command","parent_id":None,
          "parent_iteration":None,"depth":0,"entry_order":1,
          "exit_order":2*len(result["dispatch"])+2,"entry_state":pre,
          "entry_frames":copy.deepcopy(initial_frames),
          "exit_state":result["postcmd"],
          "exit_frames":copy.deepcopy(initial_frames[:-1]+[result["stack"]]),
          "exit_status":"returned"}
    dispatches=[root]
    order=2
    for i,exp in enumerate(result["dispatch"]):
        iteration,op,before,before_stack,after,after_stack=exp
        dispatches.append({"id":i+2,"op":op,"kind":"command",
            "parent_id":root_id,"parent_iteration":iteration,"depth":1,
            "entry_order":order,"exit_order":order+1,"entry_state":before,
            "entry_frames":copy.deepcopy(initial_frames[:-1]+[before_stack]),
            "exit_state":after,
            "exit_frames":copy.deepcopy(initial_frames[:-1]+[after_stack]),
            "exit_status":"returned"})
        order+=2
    command=["command","k",pre,list(initial_frames[-1]),len(initial_frames),None]
    returned=["return","k",result["postcmd"],list(result["stack"]),
              len(initial_frames),None]
    events=[command]+copy.deepcopy(result["scans"][:1])+[returned]+copy.deepcopy(result["scans"][1:])
    return mem,bounds,pre,result["post"],events,dispatches,[(command,returned)],result

def accepted(case):
    mem,bounds,pre,post,events,dispatches,k_events,_=case
    result=oracle.verify_dispatch_row(mem,bounds,pre,post,events,dispatches,
                                      k_events,ord("k"),need)
    need(result["stage1_accepted"] is False,"oracle must not accept Stage1")
    return result

def rejected(case,mutate,label):
    bad=copy.deepcopy(case)
    mutate(bad)
    mem,bounds,pre,post,events,dispatches,k_events,_=bad
    try:
        oracle.verify_dispatch_row(mem,bounds,pre,post,events,dispatches,
                                   k_events,ord("k"),need)
    except Exception:
        return
    raise AssertionError("hostile nested dispatch survived: "+label)

def main():
    positive=0
    hostile=0
    c=make_case("k+@",[[77,88],[1,2,3,3]])
    r=accepted(c)
    need(r["nested_dispatches"]==3,"three iterations")
    positive+=1
    c=make_case("k+@",[[91],[1,2,3,2]],queue=True,invert=True)
    accepted(c)
    positive+=1
    c=make_case("k+@",[[9],[5,0]])
    r=accepted(c)
    need(r["nested_dispatches"]==0,"zero count")
    positive+=1
    c=make_case("k+@",[[9],[5,-1]])
    r=accepted(c)
    need(r["nested_dispatches"]==0,"negative count")
    positive+=1
    c=make_case("k\x80@",[[9],[1,1]])
    r=accepted(c)
    need(r["nested_dispatches"]==0,"unregistered opcode")
    positive+=1
    try:
        oracle.Oracle({(0,0):107,(1,0):64,(2,0):64},
                      (0,0),(2,0)).k(oracle.State((0,0)),
                      [oracle.Cell(1,("count",))],oracle.REGISTERED)
    except oracle.Reject:
        hostile+=1
    else:
        raise AssertionError("registered unsupported @ survived")
    base=make_case("k+@",[[7,8],[3,5,1]])
    variants=[
      (lambda x:x[5][1].update(parent_id=99),"parent id"),
      (lambda x:x[5][1].update(parent_iteration=1),"parent iteration"),
      (lambda x:x[5][1]["entry_state"][0].__setitem__(0,44),"entry state"),
      (lambda x:x[5][1]["entry_frames"][-1].append(44),"entry frames"),
      (lambda x:x[5][1]["exit_frames"][-1].append(44),"exit frames"),
      (lambda x:x[5][1].update(op="-"),"target opcode"),
      (lambda x:x[5][1].update(exit_status="raised:RuntimeError"),"exit status"),
      (lambda x:x[4].append(["scanwhile",[99,0],[1,0],32,[[0,0],[2,0],True],[99,0]]),"walk event"),
      (lambda x:x[5].pop(),"missing child"),
      (lambda x:x[5].append(copy.deepcopy(x[5][1])),"extra child"),
      (lambda x:x[5][1].update(depth=2),"depth")
    ]
    for mutate,label in variants:
        rejected(base,mutate,label)
        hostile+=1
    print("qa31cy_nested_dispatch_regression PASS positives=%d hostile_rejected=%d"%
          (positive,hostile))

if __name__=="__main__":
    main()
