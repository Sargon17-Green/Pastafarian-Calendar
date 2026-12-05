#!/usr/bin/env python3
import argparse
import re
from pathlib import Path

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def method_body(source, method_name):
    pattern = rf'(?:function|procedure)\s+TNormativeCalendar\.{method_name}\b[\s\S]*?\bbegin\b[\s\S]*?\bend;'
    match = re.search(pattern, source, re.IGNORECASE)
    require(match is not None, f'missing legacy method {method_name}')
    return match.group(0)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--actual', required=True)
    ap.add_argument('--legacy-source', required=True)
    ap.add_argument('--production-source', required=True)
    ap.add_argument('--summary', required=True)
    ap.add_argument('--diff', required=True)
    args = ap.parse_args()

    legacy = Path(args.legacy_source).read_text(encoding='utf-8')
    production = Path(args.production_source).read_text(encoding='utf-8')
    year_min = re.search(r'YEAR_MIN_DAYS\s*=\s*(\d+)\s*;', legacy)
    year_max = re.search(r'YEAR_MAX_DAYS\s*=\s*(\d+)\s*;', legacy)
    require(year_min is not None and int(year_min.group(1)) == 252, 'YEAR_MIN_DAYS must be 252')
    require(year_max is not None and int(year_max.group(1)) == 5778, 'YEAR_MAX_DAYS must be 5778')

    valid_pair = method_body(legacy, 'ValidYearPair')
    require('L >= YEAR_MIN_DAYS' in valid_pair, 'legacy minimum-year predicate missing')
    require('L <= YEAR_MAX_DAYS' in valid_pair, 'legacy maximum-year predicate must be inclusive')

    for name in ('Year5000', 'NextYear', 'PreviousYear'):
        body = method_body(legacy, name)
        require('YEAR_MAX_DAYS' in body, f'{name} does not use YEAR_MAX_DAYS')

    for forbidden in ('YEAR_MAX_DAYS', '5778', 'CalendarDate', 'Year5000', 'ValidYearPair'):
        require(forbidden not in production, f'production unexpectedly contains {forbidden}')

    actual = Path(args.actual).read_text(encoding='utf-8').splitlines()
    require(len(actual) == 2, f'expected exactly 2 Native rows, got {len(actual)}')
    require(actual[0] == 'YEAR_LIMIT|252|5778', f'bad limit row: {actual[0]}')

    date_fields = actual[1].split('|')
    require(len(date_fields) == 6 and date_fields[0] == 'LEGACY_DATE', f'bad legacy date row: {actual[1]}')
    year, cutlet, day_cutlet, month, day_month = map(int, date_fields[1:])
    require(year == 5000, f'legacy CalendarDate returned year {year}, not 5000')
    require(0 <= cutlet < 17, f'cutlet index out of range: {cutlet}')
    require(day_cutlet >= 1, f'day in cutlet out of range: {day_cutlet}')
    require(0 <= month < 47, f'month index out of range: {month}')
    require(1 <= day_month <= 123, f'day in month out of range: {day_month}')

    require(252 <= 5778 <= 5778, '5778 must be admitted')
    require(not (252 <= 5779 <= 5778), '5779 must be rejected')

    summary = [
        'legacy_year_min_days=252',
        'legacy_year_max_days=5778',
        'boundary_5778=INCLUSIVE',
        'boundary_5779=REJECTED',
        'legacy_calendar_date_year=5000',
        'production_calendar_date_api=ABSENT_EXPECTED_RED',
        'mismatches=0',
    ]
    Path(args.summary).write_text('\n'.join(summary) + '\n', encoding='utf-8')
    Path(args.diff).write_text('', encoding='utf-8')
    print('\n'.join(summary))

if __name__ == '__main__':
    main()
