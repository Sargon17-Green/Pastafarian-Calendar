"""独立有限状态检查：按槽位集合和栈序列核对分配、归还及耗尽边界。"""

def explore(cap):
    # 状态：已发放上界、空闲栈、每个槽当前类别。
    start=(0,(),(0,)*cap)
    pending=[start]
    seen={start}
    edges=full=0
    while pending:
        high,idle,types=pending.pop()
        alive={k for k,t in enumerate(types) if t}
        assert len(idle)==len(set(idle))
        assert set(idle)==set(range(high))-alive
        assert high==len(idle)+len(alive)<=cap
        successors=[]
        if len(alive)==cap:
            assert not idle and high==cap
            full+=1
        else:
            j=idle[-1] if idle else high
            assert not types[j] and 0<=j<cap
            for tag in (1,2):
                new=types[:j]+(tag,)+types[j+1:]
                successors.append((max(high,j+1),idle[:-1],new))
        for j in alive:
            new=types[:j]+(0,)+types[j+1:]
            successors.append((high,idle+(j,),new))
        for s in successors:
            edges+=1
            if s not in seen:
                seen.add(s)
                pending.append(s)
    assert full==2**cap
    return len(seen),edges,full

if __name__=="__main__":
    assert __debug__
    for cap in range(1,8):
        print("容量、状态、转换、满载状态",cap,*explore(cap))
