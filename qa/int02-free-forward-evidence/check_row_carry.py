"""独立算术模型，验证逐行携带进位的位宽和整数恒等式。无原生调用。"""
from random import Random

BASE = 10**9

def integer(limbs, radix):
    v = 0
    for limb in reversed(limbs):
        v = v * radix + limb
    return v

def row_product(a, b, radix):
    out = [0] * (len(a)+len(b))
    for i, x in enumerate(a):
        carry = 0
        for j, y in enumerate(b):
            t = x*y + out[i+j] + carry
            assert 0 <= t <= radix*radix-1
            carry, out[i+j] = divmod(t,radix)
            assert 0 <= carry < radix
        assert out[i+len(b)] == 0
        out[i+len(b)] = carry
    while out and not out[-1]:
        out.pop()
    return out

def check(a, b, radix=BASE):
    before = (tuple(a),tuple(b))
    out = row_product(a,b,radix)
    assert not out or out[-1]
    assert len(out) <= len(a)+len(b)
    assert integer(out,radix) == integer(a,radix) * integer(b,radix)
    assert before == (tuple(a),tuple(b))

def main():
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    rng = Random(20261212)
    small = large = 0
    # 三进制四位的全部输入对，包括高位零和零乘数。
    vectors = [[v//(3**i)%3 for i in range(4)] for v in range(81)]
    for a in vectors:
        for b in vectors:
            check(a,b,3)
            small += 1
    for m,n in [(0,0),(0,1),(1,1),(1,1074),(13,29),(29,1023),
                (29,1024),(29,1025),(29,1074),(1024,1024)]:
        for pattern in range(3):
            def digits(k):
                if pattern == 0:
                    return [BASE-1]*k
                if pattern == 1:
                    return [BASE-1 if (k-i)%2 else 0 for i in range(k)]
                return [rng.randrange(BASE) for _ in range(k)]
            a,b = digits(m),digits(n)
            check(a,b)
            check(b,a)
            large += 2
    print("小基数全枚举",small,"十亿进制边界",large,"最大中间值",BASE**2-1)
if __name__=="__main__":
    main()
