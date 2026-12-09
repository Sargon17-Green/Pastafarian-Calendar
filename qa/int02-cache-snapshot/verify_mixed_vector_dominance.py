#!/usr/bin/env python3
"""对混合月份向量的逐阶段支配关系进行精确小域验证。"""
from itertools import product


def transform(vector, month_length):
    """计算 T_n(a)，索引从零开始，所有运算均为精确整数。"""
    result = []
    for s in range(len(vector) - month_length + 1):
        coefficient = 1
        total = vector[month_length - 1]
        for t in range(1, s + 1):
            coefficient = coefficient * (month_length + t - 2) // t
            total += coefficient * vector[month_length + t - 1]
        result.append(total)
    return result


def verify_exact_case(lengths, upper_months, upper_length):
    actual = [1] * (1 + sum(n - 1 for n in lengths))
    upper = [1] * (1 + upper_months * (upper_length - 1))

    for n in reversed(lengths):
        assert len(upper) >= len(actual)
        assert all(upper[i] >= actual[i] for i in range(len(actual)))
        assert all(upper[i] <= upper[i + 1] for i in range(len(upper) - 1))

        actual_next = transform(actual, n)
        upper_next = transform(upper, upper_length)
        assert len(upper_next) >= len(actual_next)
        assert all(upper_next[i] >= actual_next[i] for i in range(len(actual_next)))
        assert all(upper_next[i] <= upper_next[i + 1] for i in range(len(upper_next) - 1))
        actual, upper = actual_next, upper_next


def verify_full_scale_lengths():
    cases = [
        [123] * 44 + [122] * 3,
        [123 if i % 2 == 0 else 4 for i in range(47)],
        [4] * 47,
        [123] * 46,
        [4] * 46 + [123],
        [4] * 10 + [123] * 37,
    ]
    for lengths in cases:
        assert 1 <= len(lengths) <= 47
        assert all(4 <= n <= 123 for n in lengths)
        gap = 1 + 47 * 122 - (1 + sum(n - 1 for n in lengths))
        assert gap >= 0
        for n in reversed(lengths):
            gap -= 123 - n
            assert gap >= 0
        assert gap == 122 * (47 - len(lengths))


def main():
    checked = 0
    for month_count in range(1, 5):
        for lengths in product(range(4, 8), repeat=month_count):
            verify_exact_case(lengths, upper_months=4, upper_length=7)
            checked += 1
    verify_full_scale_lengths()
    print(f"通过：精确混合向量逐阶段比较 {checked} 组；全域长度不变量 6 组。")


if __name__ == "__main__":
    main()
