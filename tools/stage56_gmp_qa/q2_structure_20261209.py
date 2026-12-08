#!/usr/bin/env python3
"""Audit struktur Q2 terhadap sumber Python kanonik; bukan penerimaan penuh."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SOURCE = 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786'
CORE = 'e99f6a6b2413bed2f972ef24360a466df59e34cd'
EXPECTED = '6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47'
CONTEXT = -13334246


def wajib(ok, sebab):
    if not ok:
        raise RuntimeError('Q2_STRUCTURE_' + sebab)


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], timeout=30)


def baca(path, cap):
    wajib(path.stat().st_size <= cap, 'SIZE')
    raw = path.read_bytes()
    def unik(items):
        result = {}
        for k, v in items:
            wajib(k not in result, 'DUPLICATE')
            result[k] = v
        return result
    return raw, json.loads(raw, object_pairs_hook=unik,
                           parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def sama(actual, expected, label):
    wajib(type(actual) is type(expected), label + '_TYPE')
    if isinstance(expected, list):
        wajib(len(actual) == len(expected), label + '_LENGTH')
        for i, (a, b) in enumerate(zip(actual, expected)):
            sama(a, b, label + '_' + str(i))
    elif isinstance(expected, dict):
        wajib(actual.keys() == expected.keys(), label + '_KEYS')
        for k in expected:
            sama(actual[k], expected[k], label + '_' + k)
    else:
        wajib(actual == expected, label + '_VALUE')


def main():
    wajib(len(sys.argv) == 6, 'USAGE_CANONICAL_EXPECTED_ACTUAL_CATALOG_OUTPUT')
    root, expected, actual, catalog, output = map(lambda s: Path(s).resolve(), sys.argv[1:])
    sys.dont_write_bytecode = True
    from q2_compare_20261208 import malay
    from q1_freeze_20261208 import tuple_of
    nama_melayu = malay(catalog.read_bytes())
    wajib(not output.is_relative_to(root), 'OUTPUT_LOCATION')
    core = 'implementations/python/pastafari_calendar/core.py'
    wajib(git(root, 'rev-parse', 'HEAD').strip().decode() == SOURCE, 'HEAD')
    wajib(not git(root, 'status', '--porcelain', '--untracked-files=all'), 'DIRTY')
    raw = (root / core).read_bytes()
    wajib(hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == CORE, 'CORE_PIN')
    er, e = baca(expected, 65536)
    ar, a = baca(actual, 2 * 1024**2)
    wajib(hashlib.sha256(er).hexdigest() == EXPECTED, 'EXPECTED_PIN')
    wajib(a['status'] == 'Q2_CANDIDATE_ONLY_NOT_ACCEPTANCE' and a['source_commit'] == SOURCE
          and type(a['calculation_jdn']) is int and a['calculation_jdn'] == CONTEXT, 'IDENTITY')
    sama(a['builds'], {'4999': 1, '5000': 1, '5001': 1}, 'BUILDS')
    wajib(set(a['structures']) == {'4999', '5000', '5001'}, 'YEARS')
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root / 'implementations/python'))
    from pastafari_calendar.core import CalculationState, CUTLET_NAMES, MONTH_NAMES
    state = CalculationState(CONTEXT)
    anchor = state.get_year_5000()
    reports = []
    bukti_jahitan = []
    wajib(len(e['years']) == 3, 'FROZEN_YEARS')
    for y, frozen in zip((state.previous_year(anchor), anchor, state.next_year(anchor)), e['years']):
        sama(frozen, {'number': y.number, 'openGateIndex': y.open_index,
                      'closeGateIndex': y.close_index, 'openGateDay': y.start_jdn - 1,
                      'closeGateDay': y.end_jdn}, 'YEAR')
        s = state.get_structure(y)
        rows = []
        cursor = y.open_index
        ids = [CUTLET_NAMES.index(n) + 1 for n in s.cutlet_names]
        for i, gaps in enumerate(s.cutlet_gaps):
            rows.append({'canonicalIndex': ids[i], 'openGateIndex': cursor,
                         'closeGateIndex': cursor + gaps,
                         'firstDay': y.start_jdn + s.cutlet_start_offsets[i],
                         'lastDay': y.start_jdn + s.cutlet_end_offsets[i]})
            cursor += gaps
        wajib(cursor == y.close_index, 'GATE_END')
        want = {'cutletCount': s.cutlet_count, 'cutletPartition': list(s.cutlet_gaps),
                'cutletNameIndices': ids, 'cutlets': rows, 'monthCount': s.month_count,
                'monthLengths': list(s.month_lengths), 'monthWeaving': [m + 1 for m in s.month_weave],
                'monthNameIndices': [MONTH_NAMES.index(n) + 1 for n in s.month_names]}
        sama(a['structures'][str(y.number)], want, 'STRUCTURE_' + str(y.number))
        seams = []
        for left, right in zip(rows, rows[1:]):
            wajib(left['lastDay'] + 1 == right['firstDay'] and
                  left['closeGateIndex'] == right['openGateIndex'], 'SEAM')
            seams.append([left['lastDay'], right['firstDay']])
            rekod = []
            for t in seams[-1]:
                tup = tuple_of(state.convert(t).to_dict())
                ci = CUTLET_NAMES.index(tup[1]) + 1
                mi = MONTH_NAMES.index(tup[3]) + 1
                tup[1] = nama_melayu[0][ci - 1]
                tup[3] = nama_melayu[1][mi - 1]
                n = y.number
                rekod.append({'target': t, 'tuple': tup, 'cutlet_index': ci,
                              'month_index': mi, 'calls': {'pn': int(n == 5001),
                              'pp': int(n == 4999), 'cn': int(n == 5001),
                              'cp': int(n == 4999), 'provider': 1}})
            bukti_jahitan.append({'year': y.number, 'gate_index': left['closeGateIndex'],
                                  'records': rekod})
        reports.append({'year': y.number, 'days': len(s.month_weave),
                        'cutlets': s.cutlet_count, 'months': s.month_count,
                        'internal_seam_coordinates': seams})
    sama(a['internal_seams'], bukti_jahitan, 'INTERNAL_SEAMS')
    wajib(not git(root, 'status', '--porcelain', '--untracked-files=all'), 'DIRTY_AFTER')
    result = {'status': 'Q2_STRUCTURE_PYTHON_ONLY', 'source_commit': SOURCE,
              'actual_sha256': hashlib.sha256(ar).hexdigest(), 'expected_sha256': EXPECTED,
              'years': reports, 'stage56_accepted': False,
              'internal_seam_candidate_execution': 'PYTHON_TUPLES_EQUAL',
              'internal_seam_count': len(bukti_jahitan),
              'internal_seam_target_count': 2 * len(bukti_jahitan),
              'internal_seam_component_count': 10 * len(bukti_jahitan),
              'internal_seams': bukti_jahitan}
    with output.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, sort_keys=True)
        f.write('\n')
    print('Q2_STRUCTURE_PYTHON_ONLY years=3')


if __name__ == '__main__':
    main()
