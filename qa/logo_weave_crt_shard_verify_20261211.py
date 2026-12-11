#!/usr/bin/env python3
"""Kontrolo QA di CRT-rezidui; ne produktala kalkulo nek Native-acepto."""
import argparse
import json
import math
from pathlib import Path


def postulo(ok, mesajo):
    if not ok:
        raise ValueError(mesajo)


def kunigo(primi, paroj):
    m, n, q = 1, 0, 0
    for p, (a, b) in zip(primi, paroj, strict=True):
        inv = pow(m, -1, p)
        n += m * ((a - n) * inv % p)
        q += m * ((b - q) * inv % p)
        m *= p
    return m, n, q


def kontrolo(host, registri):
    primi = host['primeList']
    postulo(len(primi) == len(set(primi)) == 879, 'Primi: nombro o duoplo')
    for p in primi:
        postulo(4244 < p < 2**26 and p % 2 == 1 and all(p % d for d in range(3, math.isqrt(p)+1, 2)), 'Ne primo')
    n = int(host['totalDecimal'])
    q = int(host['qDecimal'])
    b = int(host['boundDecimal'])
    m = int(host['modulusDecimal'])
    postulo(0 <= q <= n <= b < m, 'Limito')
    postulo(len(registri) == 879, 'Nekorekta nombro di registri')
    paroj = []
    for i, (idx, p, a, c) in enumerate(registri, 1):
        postulo(idx == i and p == primi[i-1], 'Ordino o identeco di primo')
        postulo(0 <= a < p and 0 <= c < p, 'Reziduo exter limito')
        postulo((a, c) == (n % p, q % p), 'Nekonkordanta reziduo')
        paroj.append((a, c))
    postulo(kunigo(primi, paroj) == (m, n, q), 'Nekonkordanta CRT')
    return (len(primi), len(str(m)), len(str(n)), len(str(q)))


def lektar(paths):
    registri = []
    for path in paths:
        for line in Path(path).read_text(encoding='utf-8').splitlines():
            if line.startswith('WX_CRT_RESIDUE '):
                fields = line.split()
                postulo(len(fields) == 5, 'Nekorekta registro')
                registri.append(tuple(map(int, fields[1:])))
    return registri


def main():
    import sys
    sys.set_int_max_str_digits(10000)
    parser = argparse.ArgumentParser()
    parser.add_argument('host', type=Path)
    parser.add_argument('logs', nargs='*', type=Path)
    parser.add_argument('--host-self-test', action='store_true')
    args = parser.parse_args()
    host = json.loads(args.host.read_text(encoding='utf-8'))
    if args.host_self_test:
        postulo(not args.logs, 'Ne mixez host e Native')
        n, q = int(host['totalDecimal']), int(host['qDecimal'])
        registri = [(i, p, n % p, q % p) for i, p in enumerate(host['primeList'], 1)]
        print('HOST_SELF_TEST', *kontrolo(host, registri))
        for variant in (registri[:-1], registri[:1]+registri, registri[::-1], [(1, registri[0][1], (registri[0][2]+1)%registri[0][1], registri[0][3])]+registri[1:]):
            try:
                kontrolo(host, variant)
            except ValueError:
                continue
            raise ValueError('Negativa kontrolo ne falis')
        print('HOST_NEGATIVE_PASIS 4')
    else:
        postulo(bool(args.logs), 'Native-registri mankas')
        print('RESIDUE_DIFFERENTIAL_PASIS', *kontrolo(host, lektar(args.logs)))
        print('NE_NATIVE_GATE_ACCEPTANCE')


if __name__ == '__main__':
    main()
