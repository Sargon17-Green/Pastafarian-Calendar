#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""QA31ES: чектелген эталондук салыштыруу; календардык эсеп эмес."""
from __future__ import print_function
import binascii
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

FLAGS = ['--disable-fprint', '--no-concurrent', '--no-filesystem', '-v98', '-d2']
# QA31ER матрицасынан гана; мурдагы календардык маршруттар жок.
# Акыркы талаа: моделдин чыгарылышы; терс k үчүн талап эмес, байкоо.
CASES = [
    ('k_positive', '12342k+.@', b'', [10]),
    ('k_zero_space', '12340k  +.@', b'', [4]),
    ('k_positive_space', '12342k  +.@', b'', [10]),
    ('k_negative_observation', '123401-k+.@', b'', [7]),
    ('eof_reflect', '10v\n@._~.@', b'', [0]),
    ('byte_A', '10v\n@._~.@', b'A', [65]),
    ('block_order', '1232{..0}.@', b'', [3, 2, 1]),
    ('block_padding', '12{..0}.@', b'', [1, 0, 0]),
    ('storage_offset', '0{700p00g.0}20g.@', b'', [7, 7]),
    ('under_positive', '120{2u..0}@', b'', [0, 0]),
    ('under_negative', '0{1202-u0}..@', b'', [0, 0]),
    ('block_negative_begin', '1 02-{0}...@', b'', [0, 0, 1]),
    ('block_negative_end', '120{02-}..@', b'', [0, 0]),
]


def hx(data):
    return binascii.hexlify(data).decode('ascii')


def classify(name, rc, out, err, model):
    try:
        actual = [int(x) for x in out.split()]
    except ValueError:
        actual = None
    if rc != 0:
        status = 'TIMEOUT' if rc in (124, 137) else 'EXEC_ERROR'
    elif err or actual is None:
        status = 'OUTPUT_ERROR'
    elif name == 'k_negative_observation':
        status = 'OBSERVED_EQUAL' if actual == model else 'OBSERVED_DIFFERENT'
    else:
        status = 'MATCH' if actual == model else 'MISMATCH'
    return status, actual


def self_test():
    checks = [
        ('k_positive', 0, b'10 ', b'', [10], 'MATCH'),
        ('k_positive', 0, b'9 ', b'', [10], 'MISMATCH'),
        ('k_positive', 124, b'', b'', [10], 'TIMEOUT'),
        ('k_positive', 1, b'10', b'', [10], 'EXEC_ERROR'),
        ('k_positive', 0, b'bad', b'', [10], 'OUTPUT_ERROR'),
        ('k_positive', 0, b'10', b'warning', [10], 'OUTPUT_ERROR'),
        ('k_negative_observation', 0, b'7 ', b'', [7], 'OBSERVED_EQUAL'),
        ('k_negative_observation', 0, b'4 ', b'', [7], 'OBSERVED_DIFFERENT'),
    ]
    for name, rc, out, err, model, expected in checks:
        assert classify(name, rc, out, err, model)[0] == expected
    assert len(CASES) == len(set(x[0] for x in CASES)) == 13
    print(json.dumps({'self_test': len(checks), 'cases': len(CASES), 'native': 'NOT_RUN'}))


def main():
    if sys.argv[1:] == ['--self-test']:
        self_test()
        return 0
    if len(sys.argv) != 2 or not os.path.isabs(sys.argv[1]):
        print('Абсолюттук pyfunge жолу талап кылынат.', file=sys.stderr)
        return 2
    engine = sys.argv[1]
    if not os.path.isfile(engine) or not os.access(engine, os.X_OK):
        print('Эталондук иштеткич жеткиликсиз.', file=sys.stderr)
        return 2
    results = []
    with tempfile.TemporaryDirectory(prefix='qa31es-') if sys.version_info[0] >= 3 else TempDir() as folder:
        for name, program, inp, model in CASES:
            # Жаңы сапты кошпой, матрицадагы байттарды так сактайбыз.
            data = program.encode('ascii')
            path = os.path.join(folder, name + '.b98')
            with open(path, 'wb') as f:
                f.write(data)
            started = time.time()
            p = subprocess.Popen(['/usr/bin/timeout', '--kill-after=1s', '2s', engine] + FLAGS + [path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            out, err = p.communicate(inp)
            status, actual = classify(name, p.returncode, out, err, model)
            results.append({'case': name, 'source_sha256': hashlib.sha256(data).hexdigest(), 'source_hex': hx(data), 'stdin_hex': hx(inp), 'stdout_hex': hx(out), 'stderr_hex': hx(err), 'exit': p.returncode, 'seconds': round(time.time()-started, 6), 'model': model, 'native': actual, 'status': status})
    counts = {}
    for row in results:
        counts[row['status']] = counts.get(row['status'], 0) + 1
    print(json.dumps({'scope': 'QA31ES', 'cases': results, 'counts': counts, 'full_route': 'NOT_RUN', 'internal_state': 'NOT_MEASURED'}, sort_keys=True, indent=2))
    return 0 if counts.get('MATCH', 0) == 12 and (counts.get('OBSERVED_EQUAL', 0) + counts.get('OBSERVED_DIFFERENT', 0) == 1) else 1


class TempDir(object):
    def __enter__(self):
        self.path = tempfile.mkdtemp(prefix='qa31es-')
        return self.path
    def __exit__(self, *args):
        import shutil
        shutil.rmtree(self.path)


if __name__ == '__main__':
    sys.exit(main())
