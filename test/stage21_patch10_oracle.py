"""Independent integer model; no DUT import, snapshot model plus legacy comparator."""
import itertools
import sys
from pathlib import Path

M = 2**127 - 1
ORDERS = list(itertools.permutations(range(6)))

def save(x):
    return x % M or M

def row(f, v, tag):
    if f == 1:
        i, d, b, stones = 1, 13, [11,23,37,53,71,97], [2,3,5,7,11]
    else:
        i, d = 46, M-1
        b, stones = [M-x for x in (2,3,5,7,11,13)], [17,19,23,29,31]
    order = ORDERS[v-1]
    pours = [save(d*d+stones[k]*b[order[k]]+(3+2*k)*i) for k in range(3)] + [0]*3
    def step(read, pos):
        id_, prev, nxt = order[pos], order[(pos-1)%6], order[(pos+1)%6]
        x = read[id_] + 2*read[prev] + 3*read[nxt] + pours[pos] + d + stones[pos%5]
        return save(x*x+5*read[prev]*read[nxt]+i*(pos+1))
    legacy, snapshot = b.copy(), b.copy()
    for pos, id_ in enumerate(order):
        legacy[id_] = step(legacy, pos)
        snapshot[id_] = step(b, pos)
    assert legacy[order[0]] == snapshot[order[0]]
    assert all(legacy[id_] != snapshot[id_] for id_ in order[1:])
    return '|'.join(map(str, [tag,f,v,*[id_+1 for id_ in order],*pours,*snapshot]))

def expected():
    rows=[]
    for f in (1,2):
        rows.extend(row(f,v,'ROW') for v in range(1,721))
        rows.extend(row(f,v,'REPEAT') for v in (1,720))
    rows.extend(f'REJECT|{name}|{code}' for name,code in (
        ('I_LOW',1),('I_HIGH',1),('ORDER_DUP',2),('ORDER_RANGE',2),
        ('DROP_ZERO',3),('BOWL_ZERO',4),('STONE_ZERO',5),('POUR_ZERO',6),('POUR_TAIL',6)))
    rows.append('STAGE21_PROBE_COMPLETE')
    return rows

def check_structure():
    path = Path(__file__).resolve().parents[1] / 'src' / 'patch10_snapshot_stir.f90'
    lines = [line.split('!')[0].strip().lower() for line in path.read_text().splitlines()]
    lines = [line for line in lines if line]
    start = lines.index('vaultold=b')
    end = lines.index('b=pending')
    assert lines[start:end+1] == [
        'vaultold=b', 'pending=b', 'do k=1,6',
        'id=order(k); prev=order(modulo(k-2,6)+1); nxt=order(modulo(k,6)+1)',
        'x=bi_add(vaultold(id),bi_mul_small(vaultold(prev),2_int64))',
        'x=bi_add(x,bi_mul_small(vaultold(nxt),3_int64))',
        'x=bi_add(bi_add(bi_add(x,pour(k)),drop),stones(kind(k)))',
        'y=bi_add(bi_mul(x,x),bi_mul_small(bi_mul(vaultold(prev),vaultold(nxt)),5_int64))',
        'pending(id)=savepatch(bi_add_small(y,int(i*k,int64)))',
        'end do', 'b=pending']
    assert not any(line.startswith(('b=', 'b(')) and '=' in line for line in lines[:start])
    assert lines[end+1:] == ['status=0', 'end subroutine', 'end module']
    print('STAGE21_DELAYED_COMMIT_STRUCTURE_PASS')

def main():
    check_structure()
    assert len(ORDERS)==720 and len(set(ORDERS))==720
    assert save(0)==M and save(M)==M and save(M+1)==1
    rows=expected()
    assert len(rows)==1454
    assert rows[0].split('|')[-6:] == ["244445","174262","391739","142739","267774","86280"]
    if sys.argv[1:] == ['--self-test']:
        print('STAGE21_ORACLE_SELFTEST_PASS')
        return
    if len(sys.argv)!=2:
        raise SystemExit('usage: oracle.py <native.stdout>')
    got=Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()
    if len(got)!=len(rows):
        raise SystemExit(f'wrong line count: {len(got)} != {len(rows)}')
    for n,(actual,want) in enumerate(zip(got,rows),1):
        if actual!=want:
            raise SystemExit(f'line {n}: {actual!r} != {want!r}')
    print('ROWS=1440; ORDER_IDS=8640; POURS=8640; SNAPSHOT_BOWLS=8640')
    print('PRESERVED_FIRST=1440; CORRECTED_LATER=7200; REPEAT=4; REJECT=9')
    print('STAGE21_NATIVE_GATE_PASS')

if __name__=='__main__':
    main()
