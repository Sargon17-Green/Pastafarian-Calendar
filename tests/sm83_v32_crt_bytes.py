# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምምላሰ N በክልኤቱ ሠንጠረዥ X ወM በመሠረተ 256።"""
import json
import sys
from hashlib import sha256
from pathlib import Path

from sm83_v32_crt_sweep import FIELDS, PROJECT, check, powers


def select(row, pp, lines):
    # ዘይዓቢ ኃይል ለp≤255፡ ወቀዳምያን ቍጽራት እምዐቢይ እስከ ድኅራዊ ምርጫ።
    table = {}
    for (p, e, q), line in zip(pp, lines, strict=True):
        parts = line.split()
        check(len(parts) == len(FIELDS) and 0 <= int(parts[0]) < q, 'E_ROW')
        if p not in table or q > table[p][1]:
            table[p] = (e, q, int(parts[0]))
    small = sorted(p for p in table if p < 257)
    large = sorted((p for p in table if p >= 257), reverse=True)
    n = row['powerCount']-len(small)
    check(len(small) == row['primePowers'] == 54 and 1 <= n <= len(large), 'E_SIZE')
    selected = small+large[:n-1]+[row['lastPrime']]
    check(len(set(selected)) == row['powerCount'], 'E_REPEAT')
    return [(p, *table[p]) for p in selected]


def inverse(a, q):
    x, y, b = 1, 0, q
    while b:
        k, r = divmod(a, b)
        a, b = b, r
        x, y = y, x-k*y
    check(a == 1, 'E_COPRIME')
    return x % q


def seal(value):
    return sha256(format(value, 'x').encode('ascii')).hexdigest()


def replay(row, chosen):
    x, m = bytearray([0]), bytearray([1])
    trace = sha256()
    scanned = reads = writes = pairs = high_x = high_m = 0
    growth = [0, 0, 0]
    for p, e, q, r in chosen:
        # ንባብ እምላዕል። ዘተርፈ እምክፍለት በq ባሕቲቱ ይትዐቀብ።
        b = len(m)
        rx = rm = 0
        for i in range(b-1, -1, -1):
            rx = ((rx << 8)+x[i]) % q
            rm = ((rm << 8)+m[i]) % q
            reads += 2
        u = ((r-rx)*inverse(rm, q)) % q
        check((rx+u*rm) % q == r, 'E_DIGIT')
        # ንባብ ወጽሕፈት እምታሕት። ቀዳሚ m[i] ይደሉ ለክልኤቱ ብዜት።
        cx = cm = 0
        for i in range(b):
            a, d = x[i], m[i]
            reads += 2
            cx, x[i] = divmod(a+u*d+cx, 256)
            cm, m[i] = divmod(q*d+cm, 256)
            writes += 2
            # 255+255u+u=255+256u፡ 255q+q−1=256q−1።
            check(cx <= u and cm < q <= 65535, 'E_CARRY')
            high_x = max(high_x, cx)
            high_m = max(high_m, cm)
        check(cx <= cm, 'E_HIGH')
        while cm:
            x.append(cx & 255)
            m.append(cm & 255)
            writes += 2
            cx >>= 8
            cm >>= 8
        c = len(m)
        check(cx == 0 and b <= c == len(x) <= b+2, 'E_WIDTH')
        growth[c-b] += 1
        scanned += b
        pairs += b*((q.bit_length()+7)//8+(u.bit_length()+7)//8)
        trace.update(f'{p} {e} {q} {r} {u} {b} {c}\n'.encode('ascii'))

    # በፍጻሜ ባሕቲቱ ለማኅተም ይትነበቡ X ወM በምልኦሙ።
    n, total = int.from_bytes(x, 'little'), int.from_bytes(m, 'little')
    check(0 < n < total and (total.bit_length()+7)//8 == len(m), 'E_FINAL')
    check(reads == 4*scanned and writes == 2*(scanned+len(m)-1), 'E_TRAFFIC')
    measured = dict(Nbits=n.bit_length(), countSHA256=seal(n), Mbits=total.bit_length(),
                    modulusSHA256=seal(total), traceSHA256=trace.hexdigest(), scanned=scanned,
                    trafficBytes=reads+writes, trafficT=8*(reads+writes), scalarPairs=pairs,
                    buffersBytes=len(x)+len(m))
    check(measured == row['crt'], 'E_DIFFERENTIAL')
    return dict(tag=row['tag'], moduli=len(chosen), readBytes=reads, writtenBytes=writes,
                maxCarryX=high_x, maxCarryM=high_m, growthByBytes=growth, **measured)


def main():
    path, transcript, out = map(Path, sys.argv[1:])
    profile = json.loads(path.read_bytes())
    raw = transcript.read_bytes()
    check(profile['projectID'] == PROJECT and profile['result'] == 'PASS'
          and profile['schema'] == 'sm83-v32-crt-profile-v1'
          and profile['fields'] == FIELDS and [r['tag'] for r in profile['rows']]
          == ['S1252', 'L5778'], 'E_PROFILE')
    check(sha256(raw).hexdigest() == profile['transcriptSHA256'], 'E_SHA')
    lines, pp = raw.splitlines(), powers()
    count = len(pp)
    check(profile['powers'] == count and len(lines) == 4*count, 'E_TRANSCRIPT')
    rows = []
    for j, row in enumerate(profile['rows']):
        mirror = lines[2*j*count:(2*j+1)*count]
        rows.append(replay(row, select(row, pp, mirror)))
    report = dict(projectID=PROJECT, schema='sm83-v32-crt-bytes-v1', result='PASS',
                  transcriptSHA256=profile['transcriptSHA256'], rows=rows,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    for r in rows:
        print(r['tag'], r['moduli'], r['readBytes'], r['writtenBytes'], r['traceSHA256'])


if __name__ == '__main__':
    main()
