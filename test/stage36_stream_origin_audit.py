#!/usr/bin/env python3
"""Незалежна перевірка походження first/step та вибору з відхиленням на Stage36."""
from pathlib import Path
from math import factorial
import sys

M = (1 << 127) - 1
F = -15055671
MARKER = "STAGE_36_DISCOVERY18_GREEN"


def req(ok, message):
    if not ok:
        raise SystemExit(message)


def save(x):
    return 1 + (x - 1) % M


def day_count(d):
    return 1 if d == F else (2 * (d - F) + 1 if d > F else 2 * (F - d))


def permutation(rank):
    left, out, rank0 = [1, 2, 3, 4, 5, 6], [], rank - 1
    req(1 <= rank <= 720, "Неприпустимий ранг перестановки")
    for pos in range(1, 7):
        q, rank0 = divmod(rank0, factorial(6 - pos))
        out.append(left.pop(q))
    return out


def derive_stream(c, t, seal):
    a, b = day_count(c), day_count(t)
    distance, connection = abs(t - c) + 1, a + b
    direction = 1 if t < c else (2 if t == c else 3)
    S = [None] * 47
    S[1] = (17, 29, 43, 71, 101)
    for i in range(2, 47):
        w, b0, s, bi, r = S[i - 1]
        S[i] = (save(w*w+3*b0+i), save(b0*b0+5*s+w),
                save(s*s+7*bi+b0), save(bi*bi+11*r+s), save(r*r+13*w+bi))

    A, B, C, D = (3,5,7,9,11,13,15), (4,7,10,13,16,19,22), (6,10,14,18,22,26,30), (8,12,16,20,24,28,32)
    hk, h = (0,1,2,3,4,0,1), [None] * 8
    for k in range(1, 8):
        x = save(a+A[k-1]*b+B[k-1]*distance+C[k-1]*connection+D[k-1]*direction+sum(S[k]))
        for g in range(1, 8):
            x = save(x*x+3*x+S[k][hk[g-1]]+g)
        h[k] = x

    GA, GB = (3,5,7,11,13,17,19,23,29,31,37), (5,7,11,13,17,19,23,29,31,37,41)
    GC, GD = (7,11,13,17,19,23,29,31,37,41,43), (11,13,17,19,23,29,31,37,41,43,47)
    vk, v = (0,1,2,3,4,0,1,2,3,4,0), [None] * 47
    def prior(i, back):
        slot = i - back
        return v[slot] if slot >= 1 else h[1-slot]
    for i in range(1, 47):
        p1, p3, p7 = prior(i,1), prior(i,3), prior(i,7)
        w, b0, s, bi, r = S[i]
        x = save(w*a+b0*b+s*distance+bi*connection+r*direction+p1+3*p3+5*p7+i)
        for g in range(1, 12):
            x = save(x*x+GA[g-1]*x+GB[g-1]*p1+GC[g-1]*p3+GD[g-1]*p7+S[i][vk[g-1]])
        v[i] = x

    primes, bowls = (17,19,23,29,31,37), [None] * 7
    for q in range(1, 7):
        z = a+b*q+distance+connection+direction+primes[q-1]**2
        bowls[q] = save(z*z+q)
    stone_pos, order46 = (0,1,2,3,4,0), None
    for i in range(1, 47):
        drop = v[i]
        order = permutation((drop-1)%720+1)
        old, pour, nxt = bowls[:], [0]*7, [None]*7
        x1,x2,x3 = order[:3]
        pour[1] = save(drop*drop+S[i][0]*old[x1]+3*i)
        pour[2] = save(drop*drop+S[i][1]*old[x2]+5*i)
        pour[3] = save(drop*drop+S[i][2]*old[x3]+7*i)
        for pos in range(1, 7):
            q = order[pos-1]
            prev, nex = order[(pos-2)%6], order[pos%6]
            z = old[q]+2*old[prev]+3*old[nex]+pour[pos]+drop+S[i][stone_pos[pos-1]]
            nxt[q] = save(z*z+5*old[prev]*old[nex]+i*pos)
        bowls = nxt
        if i == 46:
            order46 = order

    for stir in range(1, 13):
        old, nxt = bowls[:], [None] * 7
        total = save(sum(old[1:])+149*stir)
        order = permutation((total-1)%720+1)
        for pos in range(1, 7):
            q = order[pos-1]
            prev, nex = order[(pos-2)%6], order[pos%6]
            z = old[q]+3*old[prev]+5*old[nex]+total+stir+pos*pos
            nxt[q] = save(z*z+7*old[prev]*old[nex])
        bowls = nxt

    pos = order46.index(1)
    next_id = order46[(pos+1)%6]
    first = save((bowls[1]+seal+181)**2+179*bowls[next_id]+seal)
    dnum = save((first+seal+1+193)**2+193*first+197*bowls[6])
    return first, (1 if dnum%2 else -1)


def rank_trace(first, step, n):
    req(1 <= first <= M and step in (-1,1) and n >= 1, "Пошкоджений потік")
    limit = (M//n)*n
    for k in range(2*n+4):
        x = 1+((first-1+step*k)%M)
        if x <= limit:
            return 1+(x-1)%n, k, x
    raise SystemExit("Відхилення не завершилося в обмеженому бюджеті")


def parse(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    req(lines and lines[-1] == MARKER and lines.count(MARKER) == 1, "Хибний маркер нативної перевірки")
    streams, years, probes = {}, {}, []
    for line in lines[:-1]:
        f = line.split("|")
        if f[0] == "STREAM":
            req(len(f)==8 and f[1] not in streams, "Некоректний/повторний STREAM")
            streams[f[1]] = tuple(map(int, f[2:]))
        elif f[0] == "YEAR":
            req(len(f)==7 and f[1] not in years, "Некоректний/повторний YEAR")
            years[f[1]] = tuple(map(int, f[2:]))
        elif f[0] == "REJECTION":
            req(len(f)==4, "Некоректний REJECTION")
            probes.append(tuple(map(int, f[1:])))
    return streams, years, probes


def main():
    req(len(sys.argv)==2, "Вкажіть шлях до нативного журналу")
    streams, years, native_probes = parse(sys.argv[1])
    routes = ("YEAR5000", "NEXT1", "NEXT2", "PREV1", "PREV2")
    req(set(streams)==set(routes) and set(years)==set(routes), "Неповний набір маршрутів")
    targets = {"YEAR5000":F, "NEXT1":years["YEAR5000"][4], "NEXT2":years["NEXT1"][4],
               "PREV1":years["YEAR5000"][3], "PREV2":years["PREV1"][3]}
    seals = {"YEAR5000":10, "NEXT1":11, "NEXT2":11, "PREV1":12, "PREV2":12}
    counts = {"YEAR5000":43, "NEXT1":5, "NEXT2":6, "PREV1":5, "PREV2":6}
    live_rejected = 0
    for route in routes:
        seal, target, first, step, n, reported = streams[route]
        req((seal,target)==(seals[route],targets[route]) and n==counts[route], f"Невірний контекст або розмір {route}")
        req((first,step)==derive_stream(F,targets[route],seals[route]), f"Невірне походження first/step {route}")
        rank, rejected, _ = rank_trace(first,step,n)
        req(rank==reported, f"Невірний ранг {route}")
        live_rejected += rejected
    expected = [(43,1,1),(43,-1,43),(5,1,1),(5,-1,5),(6,1,1),(6,-1,6)]
    req(native_probes==expected, "Нативні проби з відхиленням не збігаються")
    python_probes=[]
    for n in (43,5,6):
        rem, limit = M%n, (M//n)*n
        req(rem>0, "Синтетичний потік не створює відхилення")
        for step in (1,-1):
            rank, rejected, accepted = rank_trace(M,step,n)
            er, ek, ev = (1,1,1) if step==1 else (n,rem,limit)
            req((rank,rejected,accepted)==(er,ek,ev), f"Помилка вибору з відхиленням для n={n}, step={step}")
            python_probes.append((n,step,rank))
    req(python_probes==expected, "Еталон вибору з відхиленням мовою Python відрізняється від нативного результату")
    print(f"STAGE_36_STREAM_ORIGIN_AUDIT=PASS|streams=5/5|live_rejections={live_rejected}|rejection_probes={len(python_probes)}/6")


if __name__ == "__main__":
    main()
