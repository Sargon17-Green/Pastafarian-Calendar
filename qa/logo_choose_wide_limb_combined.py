#!/usr/bin/env python3
"""Build and verify a single-process UCBLogo batch for all 37 CHOOSE.WIDE deep cases."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

CASE_COUNT = 37
ASSERTIONS_PER_CASE = 5
CANDIDATE_V2 = 'load "qa/logo_choose_wide_limb_candidate_v2.logo'
CANDIDATE_V3 = 'load "qa/logo_choose_wide_limb_candidate_v3.logo'
EXPECTED_PREFIX = [
    'load "src/exact_integer.logo',
    'load "src/stage02_context.logo',
    'load "src/stage02_answer_at.logo',
    CANDIDATE_V3,
]
ERROR_RE = re.compile(
    r'CW_DEEP_FAIL|CW_DEEP_NATIVE_FAIL|CW_DEEP_NATIVE_COUNT_FAIL|'
    r'CW_DEEP_NATIVE_CHECK_COUNT_FAIL|You don.t say what to do with|'
    r'I don.t know how to|not enough inputs|doesn.t like|'
    r'too much recursion|out of memory',
    re.IGNORECASE,
)


def load_cases(cases_dir: Path) -> tuple[list[dict], list[str]]:
    manifest = json.loads((cases_dir / 'cases.json').read_text(encoding='utf-8'))
    if manifest.get('case_count') != CASE_COUNT:
        raise ValueError(f"case_count must be {CASE_COUNT}")
    if manifest.get('assertions_per_case') != ASSERTIONS_PER_CASE:
        raise ValueError(f"assertions_per_case must be {ASSERTIONS_PER_CASE}")
    cases = manifest.get('cases')
    if not isinstance(cases, list) or len(cases) != CASE_COUNT:
        raise ValueError(f"expected exactly {CASE_COUNT} case records")
    normalized = []
    invocations = []
    preamble_reference = None

    for expected_index, item in enumerate(cases, start=1):
        if item.get('index') != expected_index:
            raise ValueError(f"case index out of order at {expected_index}")
        tag = item.get('tag')
        filename = item.get('file')
        if not isinstance(tag, str) or not re.fullmatch(r'[a-z0-9_]+', tag):
            raise ValueError(f"invalid case tag at {expected_index}")
        if not isinstance(filename, str) or Path(filename).name != filename or not filename.endswith('.logo'):
            raise ValueError(f"invalid case filename at {expected_index}")
        path = cases_dir / filename
        raw = path.read_text(encoding='utf-8')
        v2_count = raw.count(CANDIDATE_V2)
        v3_count = raw.count(CANDIDATE_V3)
        if v2_count == 1 and v3_count == 0:
            converted = raw.replace(CANDIDATE_V2, CANDIDATE_V3, 1)
            if converted.replace(CANDIDATE_V3, CANDIDATE_V2, 1) != raw:
                raise ValueError(f"candidate loader conversion was not reversible in {filename}")
        elif v2_count == 0 and v3_count == 1:
            converted = raw
        else:
            raise ValueError(f"expected exactly one v2 or v3 candidate loader in {filename}")
        lines = converted.splitlines()
        if lines[:4] != EXPECTED_PREFIX:
            raise ValueError(f"dependency/candidate loader mismatch in {filename}")
        call_starts = [i for i, line in enumerate(lines) if line.strip() == '(cw.deep.valid']
        if len(call_starts) != 1:
            raise ValueError(f"expected exactly one cw.deep.valid invocation in {filename}")
        start = call_starts[0]
        depth = 0
        end = None
        for i in range(start, len(lines)):
            depth += lines[i].count('(') - lines[i].count(')')
            if i > start and depth == 0:
                end = i
                break
        if end is None:
            raise ValueError(f"unbalanced invocation in {filename}")
        invocation = lines[start:end + 1]
        expected_tag = f'v{expected_index:03d}_{tag}'
        if sum(expected_tag in line for line in invocation) != 1:
            raise ValueError(f"expected tag {expected_tag} missing or duplicated in {filename}")
        if any(line.strip().startswith('if :CW.DEEP.FAILED') for line in lines[:start]):
            raise ValueError(f"unexpected per-case terminal gate in preamble of {filename}")
        preamble = lines[:start]
        if preamble_reference is None:
            preamble_reference = preamble
        elif preamble != preamble_reference:
            raise ValueError(f"common preamble differs in {filename}")
        normalized.append({'index': expected_index, 'tag': tag, 'file': filename})
        invocations.extend(invocation)
        invocations.append('')

    if preamble_reference is None:
        raise ValueError('empty case manifest')
    if preamble_reference[0:4] != EXPECTED_PREFIX:
        raise ValueError('combined preamble does not load the locked v3 candidate')
    return normalized, preamble_reference + [''] + invocations


def generate(args: argparse.Namespace) -> int:
    cases, body = load_cases(args.cases_dir)
    suffix = [
        'if :CW.DEEP.FAILED [print [CW_DEEP_NATIVE_FAIL] stop]',
        f'if :CW.DEEP.CASES <> {CASE_COUNT} [print sentence [CW_DEEP_NATIVE_COUNT_FAIL] :CW.DEEP.CASES stop]',
        f'if :CW.DEEP.CHECKS <> {CASE_COUNT * ASSERTIONS_PER_CASE} [print sentence [CW_DEEP_NATIVE_CHECK_COUNT_FAIL] :CW.DEEP.CHECKS stop]',
        'print sentence [CW_DEEP_NATIVE_CASES] :CW.DEEP.CASES',
        'print sentence [CW_DEEP_NATIVE_CHECKS] :CW.DEEP.CHECKS',
        'print [CW_DEEP_NATIVE_PASS]',
        'print [CW_COMBINED_NATIVE_PASS]',
        '',
    ]
    text = '\n'.join(body + suffix)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text, encoding='utf-8', newline='\n')
    digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
    print(f'CW_COMBINED_GENERATED {len(cases)}')
    print(f'CW_COMBINED_ASSERTIONS {len(cases) * ASSERTIONS_PER_CASE}')
    print('CW_COMBINED_CANDIDATE v3')
    print(f'CW_COMBINED_DRIVER_SHA256 {digest}')
    return 0


def verify(args: argparse.Namespace) -> int:
    expected_manifest = json.loads(args.cases_json.read_text(encoding='utf-8'))
    expected_tags = [f"v{x['index']:03d}_{x['tag']}" for x in expected_manifest['cases']]
    log = args.log.read_text(encoding='utf-8', errors='replace')
    exit_code = int(args.exit_file.read_text(encoding='utf-8').strip())
    if exit_code != 0:
        raise ValueError(f'Native exit code is {exit_code}, expected 0')
    lines = [line.strip() for line in log.splitlines()]
    starts = [line.split(maxsplit=1)[1] for line in lines if line.startswith('CW_DEEP_CASE_START ')]
    if starts != expected_tags:
        raise ValueError(f'case start sequence mismatch: observed {len(starts)} cases')
    required_exact = {
        'CW_DEEP_NATIVE_BOOT': 1,
        f'CW_DEEP_NATIVE_CASES {CASE_COUNT}': 1,
        f'CW_DEEP_NATIVE_CHECKS {CASE_COUNT * ASSERTIONS_PER_CASE}': 1,
        'CW_DEEP_NATIVE_PASS': 1,
        'CW_COMBINED_NATIVE_PASS': 1,
    }
    for marker, count in required_exact.items():
        observed = sum(line == marker for line in lines)
        if observed != count:
            raise ValueError(f'marker count mismatch for {marker}: {observed}, expected {count}')
    if ERROR_RE.search(log):
        raise ValueError('Native log contains an error/failure marker')
    summary = {
        'native_exit': exit_code,
        'case_count': len(starts),
        'assertions_per_case': ASSERTIONS_PER_CASE,
        'assertion_count': CASE_COUNT * ASSERTIONS_PER_CASE,
        'candidate': 'v3',
        'result': 'PASS',
        'case_tags': starts,
    }
    if args.summary:
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(f'CW_COMBINED_NATIVE_CASES {len(starts)}')
    print(f'CW_COMBINED_NATIVE_CHECKS {CASE_COUNT * ASSERTIONS_PER_CASE}')
    print('CW_COMBINED_NATIVE_PASS')
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    g = sub.add_parser('generate')
    g.add_argument('--cases-dir', type=Path, required=True)
    g.add_argument('--output', type=Path, required=True)
    g.set_defaults(func=generate)
    v = sub.add_parser('verify')
    v.add_argument('--cases-json', type=Path, required=True)
    v.add_argument('--log', type=Path, required=True)
    v.add_argument('--exit-file', type=Path, required=True)
    v.add_argument('--summary', type=Path)
    v.set_defaults(func=verify)
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        print(f'CW_COMBINED_QA_ERROR {type(exc).__name__}: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
