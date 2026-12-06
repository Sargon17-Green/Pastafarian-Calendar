"""Independent unbounded integer oracle for DISCOVERY14; no production wide implementation."""
import csv, sys
from pathlib import Path
M = (1 << 127) - 1
NS = (1, M-1, M, M+1, M+2, M*M-1, M*M, M*M+1, M**3+1)
XS = (1, 2, M-1, M)
def reference(n, x, step):
    places = 1
    space = M
    while space < n:
        space *= M
        places += 1
    # Horner evaluation, independent of SQL and candidate.
    wide = 0
    for j in reversed(range(places)):
        wide = wide*M + (x-1+step*j)%M
    wide += 1
    limit = space - space%n
    if wide <= limit:
        accepted, advances = wide, 0
    elif step == -1:
        accepted, advances = limit, wide-limit
    else:
        accepted, advances = 1, space-wide+1
    assert 1 <= accepted <= limit
    return places, space, wide, accepted, (accepted-1)%n+1, advances
def main():
    root = Path(sys.argv[1])
    expected_keys = {(n,x,s) for n in NS for x in XS for s in (-1,1)}
    seen = set()
    red = green = rejection = 0
    places_seen = set()
    with (root/'discovery14_actual.csv').open(newline='') as inp, (root/'discovery14_expected.csv').open('w',newline='') as out:
        writer = csv.writer(out)
        writer.writerow(('n','x','step','places','space','wide','accepted','id','advances','disposition'))
        for r in csv.DictReader(inp):
            n,x,s = (int(r[k]) for k in ('n','x','step'))
            key = n,x,s
            assert key in expected_keys and key not in seen, key
            seen.add(key)
            places, space, wide, accepted, ident, advances = reference(n,x,s)
            places_seen.add(places)
            rejection += advances > 0
            fields = ('legacy_x','legacy_id','legacy_reads','short_x','short_id','short_reads')
            if n > M:
                assert all(r[k]=='' for k in fields), (key,r)
                red += 1
                disposition = 'EXPECTED_RED_NO_ROW'
            else:
                assert tuple(int(r[k]) for k in fields) == (x,(x-1)%n+1,1,accepted,ident,advances+1), (key,r)
                green += 1
                disposition = 'SHORT_GREEN'
            writer.writerow((*key,places,space,wide,accepted,ident,advances,disposition))
    assert seen == expected_keys and (red,green)==(48,24)
    assert places_seen == {1,2,3,4} and rejection > 0
    print(f'DISCOVERY14_CASES={len(seen)} RED={red} SHORT_GREEN={green} REJECTION={rejection} PLACES={sorted(places_seen)}')
    print('DISCOVERY14_INDEPENDENT_PYTHON_AUDIT=PASS')
if __name__ == '__main__':
    main()
