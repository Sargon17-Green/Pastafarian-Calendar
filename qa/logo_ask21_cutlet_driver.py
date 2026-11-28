"""Generate isolated real-ASK and guard-only Native drivers from the locked oracle."""
import argparse
import json
from pathlib import Path
from logo_ask21_cutlet_oracle import M, choose, partition

LOADS = ['src/exact_integer.logo', 'src/source_language_catalog.logo',
         'src/monster_bootstrap.logo', 'src/stage02_boundary.logo',
         'src/stage02_context.logo', 'src/stage02_ask.logo',
         'src/stage02_choose_short.logo', 'qa/logo_cutlet_partition_candidate.logo',
         'qa/logo_ask21_cutlet_candidate.logo']

def bi(n):
    sign = (n > 0) - (n < 0)
    n = abs(n)
    digits = []
    while n:
        n, d = divmod(n, 10000)
        digits.append(d)
    return f'[{sign} [{" ".join(map(str, digits or [0]))}]]'

def seq(xs):
    return '[' + ' '.join(map(str, xs)) + ']'

def context(r):
    return '[[status SAUCE_ONLY] [sauceBowls ' + seq(map(bi, r['bowls'])) + '] [sauceOrder46 ' + seq(r['order']) + ']]'

def result(n, stream, rank, parts):
    return seq([bi(n), seq([bi(stream[0]), stream[1]]), bi(rank), seq(parts)])

def generate(f, shard):
    lines = ['load "' + p for p in LOADS]
    lines += ['make "QA.AI.CHECKS 0', 'make "QA.AI.FAILED "false',
              'to qa.ai.require :ok :tag', '  make "QA.AI.CHECKS (:QA.AI.CHECKS + 1)',
              '  if not :ok [make "QA.AI.FAILED "true print sentence [AI_NATIVE_FAIL] :tag]', 'end']
    checks = []
    def check(expr, expected, tag):
        checks.append(f'qa.ai.require (equalp ({expr}) {expected}) [{tag}]')
    rows = f['valid']
    assert len(rows) == 24 and sum(r['stream'][1] == 1 for r in rows) == 12
    if shard in ('minus', 'plus'):
        step = -1 if shard == 'minus' else 1
        for i, r in enumerate(rows):
            if r['stream'][1] != step:
                continue
            check(f'qa.ai.report {context(r)} {r["g"]} {r["k"]} {r["required"]}',
                  result(r['n'], r['stream'], r['rank'], r['parts']), f'real_{i}')
        g, k, req = 137, 17, -1
        n = max(r['n'] for r in rows)
        limit = M // n * n
        assert limit < M
        for i, x in enumerate([1, limit, limit+1, M]):
            rank = choose((x, step), n)
            actual_n, parts = partition(g, k, req, rank)
            assert n == actual_n
            check(f'qa.ai.finish {g} {k} {req} {bi(n)} [{bi(x)} {step}]',
                  result(n, (x, step), rank, parts), f'tail_{i}')
        if shard == 'plus':
            bad = ['[]', 'BAD', '[1 1]', f'[{bi(0)} 1]', f'[{bi(M+1)} -1]',
                   f'[{bi(1)} 0]', f'[{bi(1)} 2]', f'[{bi(1)} 1 1]']
            for i, stream in enumerate(bad):
                # Words must be quoted as expressions in Logo.
                stream = '"BAD' if stream == 'BAD' else stream
                check(f'qa.ai.finish 6 6 -1 {bi(1)} {stream}', '[]', f'bad_stream_{i}')
            for i, (exact, opening, closing, expected) in enumerate(f['boundary']):
                exact = '"NONE' if exact == 'NONE' else bi(exact)
                check(f'qa.ai.required {exact} {bi(opening)} {bi(closing)}', str(expected), f'boundary_{i}')
    elif shard == 'guard':
        # Only in this separate process, replace real ASK with a tripwire.
        lines += ['erase "monster.stage02.ask', 'make "QA.AI.ASK.CALLS 0',
                  'to monster.stage02.ask :ctx :queriedId :seal',
                  '  make "QA.AI.ASK.CALLS (:QA.AI.ASK.CALLS + 1)', '  output []', 'end']
        ctx = context(rows[0])
        for i, (g, k, req) in enumerate(f['empty'] + f['invalid']):
            check(f'qa.ai.report {ctx} {g} {k} {req}', '[]', f'bad_domain_{i}')
        bad_contexts = ['[]', '"BAD', '[BAD]', '[[status]]', '[[status BAD]]',
                        '[[status SAUCE_ONLY] [sauceBowls []] [sauceOrder46 [1 2 3 4 5 6]]]',
                        ctx.replace('[sauceOrder46 '+seq(rows[0]['order'])+']', '[sauceOrder46 [1 2 3 4 5 5]]'),
                        ctx.replace(bi(rows[0]['bowls'][0]), bi(0), 1)]
        for i, bad in enumerate(bad_contexts):
            check(f'qa.ai.report {bad} 6 6 -1', '[]', f'bad_context_{i}')
        checks.append('qa.ai.require (:QA.AI.ASK.CALLS = 0) [zero_ask_calls]')
    else:
        raise ValueError(shard)
    expected = {'minus': 16, 'plus': 31, 'guard': 17}[shard]
    assert len(checks) == expected
    lines += checks + [f'if :QA.AI.CHECKS <> {expected} [make "QA.AI.FAILED "true]',
                      'print sentence [AI_NATIVE_CHECKS] :QA.AI.CHECKS',
                      'if :QA.AI.FAILED [print [AI_NATIVE_FALIIS] stop]', 'print [AI_NATIVE_PASIS]']
    return '\n'.join(lines) + '\n'

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--fixture', type=Path, required=True)
    p.add_argument('--shard', choices=['minus', 'plus', 'guard'], required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.write_text(generate(json.loads(a.fixture.read_text()), a.shard), encoding='utf-8')
    print('AI_HOST_DRIVER=' + a.shard)
    print('AI_HOST_CHECKS=' + str({'minus': 16, 'plus': 31, 'guard': 17}[a.shard]))

if __name__ == '__main__':
    main()
