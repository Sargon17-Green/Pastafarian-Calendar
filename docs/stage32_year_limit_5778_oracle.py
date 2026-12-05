#!/usr/bin/env python3
import argparse
import re
from pathlib import Path

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def method_body(source, pattern, label):
    match = re.search(pattern, source, re.IGNORECASE)
    require(match is not None, f'missing method {label}')
    return match.group(0)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--strict-actual', required=True)
    ap.add_argument('--strict-log', required=True)
    ap.add_argument('--fnv-actual', required=True)
    ap.add_argument('--legacy-source', required=True)
    ap.add_argument('--families-source', required=True)
    ap.add_argument('--production-source', required=True)
    ap.add_argument('--summary', required=True)
    ap.add_argument('--diff', required=True)
    args = ap.parse_args()

    legacy = Path(args.legacy_source).read_text(encoding='utf-8')
    families = Path(args.families_source).read_text(encoding='utf-8')
    production = Path(args.production_source).read_text(encoding='utf-8')
    strict_log = Path(args.strict_log).read_text(encoding='utf-8', errors='replace')

    year_min = re.search(r'YEAR_MIN_DAYS\s*=\s*(\d+)\s*;', legacy)
    year_max = re.search(r'YEAR_MAX_DAYS\s*=\s*(\d+)\s*;', legacy)
    require(year_min is not None and int(year_min.group(1)) == 252, 'YEAR_MIN_DAYS must be 252')
    require(year_max is not None and int(year_max.group(1)) == 5778, 'YEAR_MAX_DAYS must be 5778')

    valid_pair = method_body(legacy, r'function\s+TNormativeCalendar\.ValidYearPair\b[\s\S]*?\bbegin\b[\s\S]*?\bend;', 'ValidYearPair')
    require('L >= YEAR_MIN_DAYS' in valid_pair, 'legacy minimum-year predicate missing')
    require('L <= YEAR_MAX_DAYS' in valid_pair, 'legacy maximum-year predicate must be inclusive')
    for name in ('Year5000', 'NextYear', 'PreviousYear'):
        body = method_body(legacy, rf'function\s+TNormativeCalendar\.{name}\b[\s\S]*?\bbegin\b[\s\S]*?\bend;', name)
        require('YEAR_MAX_DAYS' in body, f'{name} does not use YEAR_MAX_DAYS')

    state_key = method_body(families, r'function\s+TWeavingFamily\.StateKey\b[\s\S]*?\bbegin\b[\s\S]*?\bend;', 'StateKey')
    require("IntToStr(OpenedUpTo) + '/' + IntToStr(ClosedUpTo) + ':'" in state_key, 'StateKey prefix changed')
    count_all = method_body(families, r'function\s+TWeavingFamily\.CountAll\b[\s\S]*?\bbegin\b[\s\S]*?\bend;', 'CountAll')
    normalized_count = re.sub(r'\s+', '', count_all)
    require('Remaining:=CloneIntArray(FLengths);' in normalized_count, 'CountAll no longer clones the full length vector')
    require('CountState(Remaining,0,0)' in normalized_count, 'CountAll initial state is no longer (0,0)')

    hashkey = method_body(families, r'function\s+TWeavingFamily\.HashKey\b[\s\S]*?\bbegin\b[\s\S]*?\bend;', 'HashKey')
    require('UInt64($CBF29CE484222325)' in hashkey, 'FNV-1a 64-bit offset basis changed')
    require('UInt64(1099511628211)' in hashkey, 'FNV-1a 64-bit prime changed')
    require('Result := Result xor Ord(Key[I])' in hashkey, 'FNV xor step changed')
    require('Result := Result * UInt64(1099511628211)' in hashkey, 'FNV multiplication path changed')

    strict_actual = Path(args.strict_actual).read_text(encoding='utf-8').splitlines()
    require(strict_actual == ['YEAR_LIMIT|252|5778'], f'unexpected strict stdout: {strict_actual}')
    require('EIntOverflow: Arithmetic overflow' in strict_log, 'strict expected-red exception missing')
    required_frames = [
        r'HASHKEY,\s+line 342 of test/NormativeFamilies.pas',
        r'FINDSLOT,\s+line 352 of test/NormativeFamilies.pas',
        r'MEMOTRYGET,\s+line 393 of test/NormativeFamilies.pas',
        r'COUNTSTATE,\s+line 445 of test/NormativeFamilies.pas',
        r'COUNTALL,\s+line 474 of test/NormativeFamilies.pas',
        r'BUILDYEARSTRUCTURE,\s+line 577 of test/NormativeCalendarOracle.pas',
        r'CALENDARDATE,\s+line 595 of test/NormativeCalendarOracle.pas',
    ]
    for frame in required_frames:
        require(re.search(frame, strict_log) is not None, f'expected legacy stack frame missing: {frame}')

    offset = 0xCBF29CE484222325
    prime = 1099511628211
    first_product = (offset ^ ord('0')) * prime
    require(first_product > 0xFFFFFFFFFFFFFFFF, 'FNV first multiplication unexpectedly does not overflow UInt64')
    expected_hex = f'FNV64_FIRST_STEP|{first_product & 0xFFFFFFFFFFFFFFFF:016X}'
    fnv_actual = Path(args.fnv_actual).read_text(encoding='utf-8').splitlines()
    require(fnv_actual == [expected_hex], f'FNV64 wrap output mismatch: {fnv_actual}, expected {expected_hex}')
    require(expected_hex == 'FNV64_FIRST_STEP|AF63AD4C86019CAF', 'unexpected FNV first-step oracle value')

    for forbidden in ('YEAR_MAX_DAYS', '5778', 'CalendarDate', 'Year5000', 'ValidYearPair'):
        require(forbidden not in production, f'production unexpectedly contains {forbidden}')

    summary = [
        'legacy_year_min_days=252',
        'legacy_year_max_days=5778',
        'boundary_5778=INCLUSIVE',
        'boundary_5779=REJECTED',
        'strict_mode_expected_red=EIntOverflow_HASHKEY_FNV64_WRAP',
        'live_legacy_stack=CALENDARDATE_TO_HASHKEY_CONFIRMED',
        'fnv64_wrap_microprobe=AF63AD4C86019CAF',
        'production_calendar_date_api=ABSENT_SCOPE_FINDING',
        'mismatches=0',
    ]
    Path(args.summary).write_text('\n'.join(summary) + '\n', encoding='utf-8')
    Path(args.diff).write_text('', encoding='utf-8')
    print('\n'.join(summary))

if __name__ == '__main__':
    main()
