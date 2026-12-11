# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
# ዳግም ቍጽር እምCSV፤ ዘእንበለ ዘJavaScript plan ጥሪ።
import csv
import gzip
import hashlib
import io
import json
import sys
from pathlib import Path

report_path, histogram_path, output_path = map(Path, sys.argv[1:4])
report = json.loads(report_path.read_text())
packed = histogram_path.read_bytes()
plain = gzip.decompress(packed)
assert len(plain) == report['histogram']['plainBytes']
assert hashlib.sha256(plain).hexdigest() == report['histogram']['plainSHA256']
assert hashlib.sha256(packed).hexdigest() == report['histogram']['gzipSHA256']
profiles = {x['tag']: x for x in report['profiles']}
totals = {tag: dict(calls=0, fast=0, pairs=0, bins=0, leaves={t: 0 for t in report['thresholds']}) for tag in profiles}
seen = set()
for row in csv.DictReader(io.StringIO(plain.decode())):
    tag = row['phase']
    a, b, fast, count = (int(row[k]) for k in ('a_bytes', 'b_bytes', 'fast', 'count'))
    key = (tag, a, b, fast)
    assert key not in seen and count > 0 and fast in (0, 1)
    seen.add(key)
    z = totals[tag]
    z['calls'] += count
    z['bins'] += 1
    if fast:
        z['fast'] += count
        continue
    assert min(a, b) > 0
    z['pairs'] += count * a * b
    p = 1 << (min(a, b) - 1).bit_length()
    blocks = (max(a, b) + p - 1) // p
    for t in report['thresholds']:
        leaf_width = min(p, t)
        depth = (p // leaf_width).bit_length() - 1
        z['leaves'][t] += count * blocks * 3 ** depth * leaf_width ** 2
assert len(seen) == report['histogram']['rows']
for tag, z in totals.items():
    p = profiles[tag]
    assert (z['calls'], z['fast'], z['pairs'], z['bins']) == (p['calls'], p['fast'], p['schoolbookPairs'], p['widthBins'])
    for t, leaves in z['leaves'].items():
        assert leaves == p['totals'][str(t)]['leafCalls']
        assert leaves * 152 == p['totals'][str(t)]['leafRoutine152TLower']
result = dict(schema='sm83-v32-karatsuba-histogram-audit-v1', projectID=report['projectID'], result='PASS', rows=len(seen), profiles=len(profiles), thresholdTotals=len(profiles)*len(report['thresholds']), plainSHA256=hashlib.sha256(plain).hexdigest(), sourceSHA256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), targetNativeExecuted=False, fullStageAccepted=False)
output_path.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result))
