"""离线复核两次指定配对的原始压缩包，不执行包内程序。"""
import hashlib
import io
import json
from itertools import accumulate
from pathlib import Path
import re
import sys
from zipfile import ZipFile
if not __debug__ or len(sys.argv) != 2:
    raise SystemExit('用法：python3 verify_pairs.py 原始工件.zip，必须启用断言')
archive = Path(sys.argv[1])
assert archive.stat().st_size < 2000000
data = archive.read_bytes()
fingerprint = hashlib.sha256(data).hexdigest()
if fingerprint == '7aa17a5a5f8e17e12fa59b1a903b0040fd7fab2bbb8c293dd7e15271748700ca':
    identity = ['1416f2d5901cec84ac4a024c3f42cfa9ab77e541', '49104080316', '1']
    versions = ('row', 'step')
    cases = {'TEN': list(range(94, 113, 2)), 'FOURTEEN': list(range(105, 119))}
    model_sha = '63a3861d7f478bead9c452034bd90f6420c8d51f53a72ed13d45bc5cb09503e9'
elif fingerprint == '4f109f8d780d1843031a3b007f9ebb048c3d4a553c40d7c75746b2d2840f74ec':
    identity = ['7137175071173d7f59ad59e013aa1aaf9cf1aec5', '49104816948', '1']
    versions = ('step', 'pairwide')
    cases = {'ELEVEN': list(range(87, 118, 3)), 'FIFTEEN': list(range(104, 119))}
    model_sha = '0f8f674df0e53a50eb57c5ec312fbb4c63f3ef26b5d7be93e158544ad65b6688'
else:
    raise SystemExit('未识别的压缩包摘要')
with ZipFile(io.BytesIO(data)) as z:
    assert len(z.namelist()) == len(set(z.namelist()))
    assert z.testzip() is None
    files = {name: z.read(name) for name in z.namelist()}

def get(name):
    return files[name].decode()

def digest(name):
    return hashlib.sha256(files[name]).hexdigest()
entries = []
for line in get('SHA256SUMS').splitlines():
    value, path = line.split('  ', 1)
    path = path.removeprefix('./')
    assert digest(path) == value, path
    entries.append(path)
assert sorted(entries + ['SHA256SUMS']) == sorted(files)
assert get('identity.txt').split() == identity
assert get('limits.txt') == '55\n60\n786432\n786432\n'
assert get('compiler.log').startswith('cobc (GnuCOBOL) 3.1.2.0\n')
assert digest('expected.json') == model_sha
services = {'row': '69bf3e1536c9f7ea0943503930c1533f89f19b32c439fe2635f38a4b937b57b4', 'step': '9bcdbff7eb0a3dcf9c15c50b388d657b88d85a202bbdf712f40b661db413ac11', 'pairwide': '0021827cd81d14c583f658dd4ffd4a25b6f768b238eaa207286555b3447cf9cf'}
for name in versions:
    assert digest(name + '.cob') == services[name]
    assert digest(name) + '  proof/' + name in get('binaries.txt').splitlines()
print('运行', identity[1], '压缩包与清单', len(files), len(entries))
for mode, lengths in cases.items():
    expected = json.loads(get('expected.json'))[mode]
    assert expected['lengths'] == lengths

    def d(v):
        return (len(str(v)) + 8) // 9
    cum = list(accumulate(lengths))
    word = [k for k, n in enumerate(lengths, 1) for _ in range(n)]
    pivot = cum[-2]
    word[pivot - 1:pivot + 1] = [len(lengths), len(lengths) - 1]
    assert word == expected['word']
    # 用二项式相邻项与前缀和重建块长，不调用仓库的输入生成器。
    cells = [None] * (len(lengths) + 1)
    cells[-1] = [1] * (1 + sum(lengths) - len(lengths))
    totals = [0] * 5
    folded = 0
    fallback = 0
    for k in range(len(lengths), 0, -1):
        n = lengths[k - 1]
        prev = cells[k]
        z = 0
        c = 1
        cells[k - 1] = []
        for i, x in enumerate(prev[n - 1:]):
            if i:
                c, r = divmod(c * (n + i - 2), i)
                assert r == 0
            a, b = (d(c), d(x))
            if max(a, b) <= 1024:
                folded += (a + 1) // 2 * ((b + 1) // 2)
            else:
                fallback += 1
            z += c * x
            cells[k - 1].append(z)
            totals = [s + t for s, t in zip(totals, [1, a, b, d(c * x), a * b])]
    assert totals == expected['total']['MUL']
    # 仅交换位置需要先排除第一个串。
    opened = 0
    seq = []
    for pos, choice in enumerate(word, 1):
        if opened:
            av = cum[opened - 1] - pos + 1
            for sym in [opened, choice] if pos == pivot else [choice]:
                indexes = ([av, av - 1] if av else [0]) if sym > opened else [av - 1]
                for slot, idx in enumerate(indexes, 1):
                    assert 0 <= idx < len(cells[opened])
                    seq.append(('CACHE_READ', opened, pos, sym, av, idx + 1, slot, d(cells[opened][idx])))
        if choice > opened:
            opened = choice
            seq.append(('CACHE_ROW', opened, len(cells[opened])))
    assert not fallback
    print(mode, '原乘积对', totals[-1], '模型双块乘积对', folded, '读取', len(seq) - opened, '块', sum((x[-1] for x in seq if x[0] == 'CACHE_READ')))
    baseline = None
    for version in versions:
        key = mode + '-' + version
        read = lambda ext: get(key + '.' + ext)
        assert read('exit') == '0\n' and read('err') == ''
        rows = [ln.split() for ln in read('log').splitlines()]
        assert {r[0] for r in rows} == set('QA_MEMORY QA_BASE DIAG_MODE QA_BEGIN DIAG_PHASE DIAG_STAT DIAG_ROW CACHE_ROW CACHE_READ QA_STATUS DIAG_GLOBAL_PEAK QA_RETURN_LIVE QA_INPUT_PRESERVED QA_WORD QA_FINAL_LIVE QA_FINAL_ARENA QA_COMPLETE'.split())
        assert all((r[1] == 'U' for r in rows if r[0].startswith('CACHE_')))

        def nums(t):
            return [list(map(int, r[1:])) for r in rows if r[0] == t]
        assert rows[-1] == ['QA_COMPLETE'] and rows.count(['QA_INPUT_PRESERVED']) == 1
        assert nums('QA_BEGIN') == [[len(lengths), sum(lengths), 2]] and [r[1] for r in rows if r[0] == 'DIAG_MODE'] == [mode]
        assert all((nums(t) == [[0]] for t in ['QA_STATUS', 'QA_FINAL_LIVE', 'QA_FINAL_ARENA']))
        assert nums('QA_BASE') == nums('QA_RETURN_LIVE') == [[1]]
        assert nums('QA_WORD') == [[i, n] for i, n in enumerate(word, 1)]
        assert nums('DIAG_ROW') == expected['rows']
        assert [(r[0], *map(int, r[2:])) for r in rows if r[0].startswith('CACHE_') and r[1] == 'U'] == seq
        assert nums('DIAG_PHASE') == [r[:4] for r in expected['receipts']]
        [[peak]] = nums('DIAG_GLOBAL_PEAK')
        assert 0 < peak <= 2000000
        mem = [r for r in rows if r[0] == 'QA_MEMORY']
        assert [r[1] for r in mem] == ['BASE', 'RETURN', 'FINAL']
        for _, _, v, r, p, h in mem:
            assert 0 < int(v) <= int(p) <= 805306368 and 0 < int(r) <= int(h) <= 805306368
        index = -1
        obs = []
        stable = []
        last = {}
        for r in rows:
            if r[0] == 'QA_MEMORY':
                continue
            if r[0] == 'DIAG_PHASE':
                index += 1
                obs.append({})
            if r[0] == 'DIAG_STAT':
                phase, k, pos, done = map(int, r[1:5])
                assert index >= 0 and [phase, k, pos, done] == expected['receipts'][index][:4]
                op = r[5]
                assert op not in obs[-1]
                obs[-1][op] = list(map(int, r[6:11]))
                ns, top, live, scan = map(int, r[11:])
                t = (phase, k, op)
                assert 0 <= live <= top <= peak and (not scan) and (ns >= last.get(t, 1))
                last[t] = ns
                r = r[:11] + r[12:]
            stable.append(r)
        assert obs == [r[4] for r in expected['receipts']]
        if baseline is None:
            baseline = stable
        assert stable == baseline
        stable_digest = hashlib.sha256(json.dumps(stable, separators=(',', ':')).encode()).hexdigest()
        timings = read('time')

        def metric(tag):
            return re.search(re.escape(tag) + ':\\s*([\\d.:]+)', timings)[1]
        cpu = sum((float(metric(t + ' time (seconds)')) for t in ('User', 'System')))
        wall = 0
        for n in metric('Elapsed (wall clock) time (h:mm:ss or m:ss)').split(':'):
            wall = 60 * wall + float(n)
        rss = int(metric('Maximum resident set size (kbytes)'))
        assert metric('Exit status') == '0' and 'terminated by signal' not in timings and (cpu <= 55) and (wall <= 85) and (0 < rss * 1024 <= 805306368)
        # 每次采样都是累计量，同一阶段、月份、操作只取末值。
        byop = {op: sum((ns for (_, _, kind), ns in last.items() if op == kind)) for op in expected['total']}
        report = json.loads(read('json'))
        assert report['stable_sha256'] == stable_digest and report['operations_ns'] == byop and (not report['full_rank_accepted'])
        assert report['phases'] == len(obs) and report['symbols'] == len(word) and (report['groups'] == len(last))
        assert report['peak'] == peak and report['rss_kib'] == rss and (report['cpu_s'] == cpu) and (report['wall_s'] == wall)
        assert report['service_ns'] == sum(byop.values())
        print(key, '检查点', len(obs), '符号', len(word), '峰值节点', peak, '虚拟内存峰值字节', max((int(r[4]) for r in mem)), '常驻内存峰值 KiB', rss)
        print('进程 CPU 秒', round(cpu, 2), '墙钟秒', wall, '操作纳秒', byop)
        print('乘法服务每原始乘积对纳秒', round(byop['MUL'] / totals[-1], 2), '确定性摘要', stable_digest)
