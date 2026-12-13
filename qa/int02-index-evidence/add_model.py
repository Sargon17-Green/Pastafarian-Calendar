"""离线核对无符号绝对值加法的单次减基数规则，未执行原生。"""
from itertools import product
from random import Random

if not __debug__:
    raise SystemExit("禁止关闭断言")

B = 10**9


def digit(a, b, carry, base):
    total = a + b + carry
    if total >= base:
        return 1, total - base
    return 0, total


def check_digits():
    count = 0
    for base in range(2, 101):
        for a, b, carry in product(range(base), range(base), (0, 1)):
            assert digit(a, b, carry, base) == divmod(a+b+carry, base)
            count += 1
    rng = Random(20261213)
    boundary = (0, 1, B//2-1, B//2, B-2, B-1)
    for a, b, carry in product(boundary, boundary, (0, 1)):
        assert digit(a, b, carry, B) == divmod(a+b+carry, B)
        count += 1
    for _ in range(100000):
        a, b, carry = rng.randrange(B), rng.randrange(B), rng.randrange(2)
        assert digit(a, b, carry, B) == divmod(a+b+carry, B)
        count += 1
    return count


def check_chains():
    count = 0
    for size in (1, 2, 3, 9, 127, 128, 1023, 1024, 1025, 1074, 2048):
        high = B**size
        for x, y in product((0, 1, B-1, high//B, high//2, high-1), repeat=2):
            a, b = x, y
            actual = carry = 0
            scale = 1
            while a or b or carry:
                a, left = divmod(a, B)
                b, right = divmod(b, B)
                carry, out = digit(left, right, carry, B)
                assert carry in (0, 1) and 0 <= out < B
                actual += out*scale
                scale *= B
            assert actual == x+y
            count += 1
    return count


if __name__ == "__main__":
    print("单块检查", check_digits(), "链式整数模型", check_chains())
