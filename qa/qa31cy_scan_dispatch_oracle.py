"""Independent bounded oracle for PyFunge 0.5-rc2 k/walk dispatch."""
from dataclasses import dataclass, replace

class Reject(ValueError):
    pass

def need(ok, why):
    if not ok:
        raise Reject(why)

def add(p, d):
    return tuple(a+b for a,b in zip(p,d))

def sub(p, d):
    return tuple(a-b for a,b in zip(p,d))

@dataclass(frozen=True)
class State:
    p: tuple
    d: tuple = (1,0)
    offset: tuple = (0,0)
    string: bool = False
    queue: bool = False
    invert: bool = False
    def wire(self):
        return [list(self.p),list(self.d),list(self.offset),
                self.string,self.queue,self.invert]

@dataclass(frozen=True)
class Cell:
    value: int
    roots: tuple

class Oracle:
    def __init__(self, mem, lo, hi, dirty=True, budget=100000):
        self.mem=dict(mem)
        self.lo=tuple(lo)
        self.hi=tuple(hi)
        self.dirty=dirty
        need(len(self.lo)==len(self.hi)==2 and
             all(a<=b for a,b in zip(self.lo,self.hi)), "bounds")
        self.budget=budget
        self.events=[]

    def spend(self):
        self.budget-=1
        need(self.budget>=0, "bounded execution exhausted")

    def get(self,p):
        return self.mem.get(p,32)

    def bounds(self):
        return [list(self.lo),list(self.hi),self.dirty]

    def inside(self,p):
        return all(a<=v<=b for a,v,b in zip(self.lo,p,self.hi))

    def normalize(self,p,d):
        if self.inside(p):
            return p
        need(d!=(0,0), "zero delta outside bounds")
        q=p
        last=None
        while True:
            self.spend()
            if self.inside(q):
                last=q
            elif last is not None:
                break
            if any((v<a and x>=0) or (v>b and x<=0)
                   for v,x,a,b in zip(q,d,self.lo,self.hi)):
                break
            q=sub(q,d)
        need(last is not None, "reverse ray misses bounds")
        self.events.append(["normalize",list(p),list(d),self.bounds(),list(last)])
        return last

    def scan(self,p,d,value,until):
        start=p
        seen=set()
        while (self.get(p)!=value) if until else (self.get(p)==value):
            self.spend()
            need(p not in seen, "nonterminating scan")
            seen.add(p)
            p=add(p,d)
            if not self.inside(p):
                p=self.normalize(p,d)
        self.events.append(["scanuntil" if until else "scanwhile",
                            list(start),list(d),value,self.bounds(),list(p)])
        return p

    def walk(self,s):
        p=add(s.p,s.d)
        if s.string:
            if self.get(s.p)==32:
                p=self.scan(p,s.d,32,False)
        else:
            if self.get(p)==59:
                p=add(self.scan(add(p,s.d),s.d,59,True),s.d)
            seen=set()
            while True:
                self.spend()
                need(p not in seen, "nonterminating comment walk")
                seen.add(p)
                p=self.scan(p,s.d,32,False)
                if self.get(p)!=59:
                    break
                p=add(self.scan(add(p,s.d),s.d,59,True),s.d)
        return replace(s,p=p)

    def pop(self,stack,s):
        return stack.pop(0 if s.queue else -1) if stack else Cell(0,("underflow",))

    def push(self,stack,s,c):
        if s.invert:
            stack.insert(0,c)
        else:
            stack.append(c)

    def inner(self,op,s,stack):
        self.spend()
        if op in "0123456789abcdef":
            self.push(stack,s,Cell(int(op,16),("literal:"+op,)))
        elif op in ("+","-","*",chr(96)):
            b,a=self.pop(stack,s),self.pop(stack,s)
            fn={"+":lambda:a.value+b.value,
                "-":lambda:a.value-b.value,
                "*":lambda:a.value*b.value,
                chr(96):lambda:int(a.value>b.value)}[op]
            self.push(stack,s,Cell(fn(),tuple(sorted(set(a.roots+b.roots)))))
        elif op=="!":
            a=self.pop(stack,s)
            self.push(stack,s,Cell(int(not a.value),a.roots))
        elif op=="$":
            self.pop(stack,s)
        elif op==":":
            a=self.pop(stack,s)
            self.push(stack,s,a)
            self.push(stack,s,a)
        elif op=="n":
            stack.clear()
        elif op=="#":
            s=replace(s,p=add(s.p,s.d))
        elif op=="r":
            s=replace(s,d=tuple(-v for v in s.d))
        elif op in "><^v":
            s=replace(s,d={">":(1,0),"<":(-1,0),
                           "^":(0,-1),"v":(0,1)}[op])
        elif op in "_|":
            a=self.pop(stack,s)
            s=replace(s,d=((-1,0) if a.value else (1,0))
                      if op=="_" else ((0,-1) if a.value else (0,1)))
        elif op=='"':
            s=replace(s,string=not s.string)
        elif op in " z":
            pass
        else:
            raise Reject("unsupported nested instruction "+repr(op))
        return s

    def k(self,s,stack,registered):
        need(not s.string and self.get(s.p)==107, "not executable k")
        stack=list(stack)
        count=self.pop(stack,s)
        n=count.value
        need(abs(n)<=1024, "iteration cap")
        look=self.walk(s)
        op=chr(self.get(look.p))
        dispatch=[]
        if n==0:
            postcmd=look
        else:
            postcmd=s
            if op in registered:
                for i in range(max(0,n)):
                    before=postcmd.wire()
                    vals=[c.value for c in stack]
                    postcmd=self.inner(op,postcmd,stack)
                    dispatch.append([i,op,before,vals,postcmd.wire(),
                                     [c.value for c in stack]])
        post=self.walk(postcmd)
        return {"count":n,"count_roots":list(count.roots),
                "look":look.wire(),"selected":op,"dispatch":dispatch,
                "postcmd":postcmd.wire(),"post":post.wire(),
                "stack":[c.value for c in stack],
                "roots":[list(c.roots) for c in stack],
                "scans":self.events}

REGISTERED=frozenset(
    " !" + chr(34) + "#$%&'()*+,-./0123456789:;<>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[" +
    chr(92) + "]^_" + chr(96) + "abcdefgjknpqrsuvwxyz{|}~"
)

def _frames(value, need_fn):
    need_fn(isinstance(value,list) and len(value)>=1,
            "dispatch stack-stack shape")
    need_fn(all(isinstance(frame,list) and
                all(type(v) is int for v in frame) for frame in value),
            "dispatch stack frame values")
    return [list(frame) for frame in value]

def _wire_state(value):
    return [list(value[0]),list(value[1]),list(value[2]),
            value[3],value[4],value[5]]

def verify_dispatch_row(mem,bounds,pre,post,events,dispatches,
                        k_events,opcode,need_fn):
    """Verify one v4 row. Only k-driven nested dispatch is modeled."""
    need_fn(isinstance(dispatches,list), "dispatch list shape")
    if opcode!=ord("k") or pre[3]:
        need_fn(not dispatches,
                "nested dispatch outside executable k is unsupported")
        need_fn(not k_events, "unexpected executable k event")
        return None

    need_fn(len(k_events)==1, "exactly one executable k frame required")
    by_id={}
    order_values=[]
    for d in dispatches:
        need_fn(isinstance(d,dict), "dispatch record shape")
        for key in ("id","op","kind","parent_id","parent_iteration","depth",
                    "entry_order","exit_order","entry_state","entry_frames",
                    "exit_state","exit_frames","exit_status"):
            need_fn(key in d, "dispatch field missing: "+key)
        ident=d["id"]
        need_fn(type(ident) is int and ident>0 and ident not in by_id,
                "dispatch id uniqueness")
        need_fn(isinstance(d["op"],str) and len(d["op"])==1,
                "dispatch opcode")
        need_fn(d["kind"]=="command", "unsupported dispatch kind")
        need_fn(type(d["depth"]) is int and d["depth"]>=0,
                "dispatch depth")
        need_fn(type(d["entry_order"]) is int and
                type(d["exit_order"]) is int and
                d["entry_order"]<d["exit_order"], "dispatch order")
        need_fn(d["exit_status"]=="returned",
                "nested dispatch did not return")
        _frames(d["entry_frames"],need_fn)
        _frames(d["exit_frames"],need_fn)
        need_fn(isinstance(d["entry_state"],list) and
                len(d["entry_state"])==6 and
                isinstance(d["exit_state"],list) and
                len(d["exit_state"])==6, "dispatch state shape")
        by_id[ident]=d
        order_values.extend((d["entry_order"],d["exit_order"]))

    need_fn(sorted(order_values)==list(range(1,2*len(dispatches)+1)),
            "dispatch order sequence")
    need_fn(dispatches==sorted(dispatches,key=lambda d:d["entry_order"]),
            "dispatch records not in entry order")
    roots=[d for d in dispatches if d["parent_id"] is None]
    need_fn(len(roots)==1 and roots[0]["op"]=="k" and
            roots[0]["depth"]==0 and roots[0]["parent_iteration"] is None,
            "k root dispatch missing or ambiguous")
    root=roots[0]
    for d in dispatches:
        parent_id=d["parent_id"]
        if parent_id is None:
            continue
        need_fn(parent_id in by_id, "dispatch parent missing")
        parent=by_id[parent_id]
        need_fn(parent["op"]=="k", "unsupported nested dispatch parent")
        need_fn(d["depth"]==parent["depth"]+1, "dispatch nesting depth")
        need_fn(type(d["parent_iteration"]) is int and
                d["parent_iteration"]>=0, "k parent iteration missing")
        need_fn(parent["entry_order"]<d["entry_order"]<d["exit_order"]<
                parent["exit_order"], "dispatch is not nested within parent")

    command_event,return_event=k_events[0]
    need_fn(command_event[:2]==["command","k"] and
            return_event[:2]==["return","k"], "k event identity")
    need_fn(root["entry_state"]==_wire_state(pre) and
            command_event[2]==_wire_state(pre), "k entry state mismatch")
    entry_frames=_frames(root["entry_frames"],need_fn)
    exit_frames=_frames(root["exit_frames"],need_fn)
    need_fn(len(entry_frames)==command_event[4] and
            entry_frames[-1]==command_event[3], "k entry stack-stack mismatch")
    need_fn(len(exit_frames)==return_event[4] and
            exit_frames[-1]==return_event[3], "k exit stack-stack mismatch")
    need_fn(root["exit_state"]==return_event[2], "k exit state mismatch")
    need_fn(entry_frames[:-1]==exit_frames[:-1],
            "k changed SOSS; full stack-stack model required")

    s=State(tuple(pre[0]),tuple(pre[1]),tuple(pre[2]),
            pre[3],pre[4],pre[5])
    stack=[Cell(v,("entry:%d"%i,)) for i,v in enumerate(entry_frames[-1])]
    oracle=Oracle(mem,bounds[0],bounds[1],dirty=bounds[2])
    result=oracle.k(s,stack,REGISTERED)
    need_fn(result["postcmd"]==root["exit_state"],
            "independent k post-command state mismatch")
    need_fn(result["post"]==post, "independent k final walk state mismatch")
    need_fn(result["stack"]==exit_frames[-1],
            "independent k final TOSS mismatch")
    actual_scans=[e for e in events
                  if e[0] in ("normalize","scanwhile","scanuntil")]
    need_fn(result["scans"]==actual_scans,
            "independent k walk/scan/bounds sequence mismatch")

    children=sorted((d for d in dispatches if d["parent_id"]==root["id"]),
                    key=lambda d:d["parent_iteration"])
    expected=result["dispatch"]
    need_fn(len(children)==len(expected),
            "nested dispatch count differs from independent k replay")
    need_fn(len(dispatches)==1+len(children),
            "unexpected recursive or unrelated nested dispatch")
    for i,(exp,actual) in enumerate(zip(expected,children)):
        iteration,op,before,before_stack,after,after_stack=exp
        need_fn(iteration==i and actual["parent_iteration"]==i,
                "nested parent iteration sequence")
        need_fn(actual["op"]==op, "nested dispatch target opcode")
        need_fn(actual["depth"]==1, "nested dispatch depth")
        need_fn(actual["entry_state"]==before and
                actual["exit_state"]==after, "nested dispatch state transition")
        expected_before=entry_frames[:-1]+[before_stack]
        expected_after=entry_frames[:-1]+[after_stack]
        need_fn(_frames(actual["entry_frames"],need_fn)==expected_before,
                "nested dispatch full entry stack-stack")
        need_fn(_frames(actual["exit_frames"],need_fn)==expected_after,
                "nested dispatch full exit stack-stack")
        need_fn(actual["exit_status"]=="returned",
                "nested dispatch exit status")
        if i:
            need_fn(children[i-1]["exit_order"]<actual["entry_order"],
                    "nested iteration order overlap")
    return {"selected":result["selected"],"count":result["count"],
            "nested_dispatches":len(children),"walk_events":len(result["scans"]),
            "stage1_accepted":False}
