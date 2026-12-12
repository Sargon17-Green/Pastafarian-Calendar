#!/usr/bin/env python3
"""المرحلة 23. فحص الإعادة والتداخل والطفرات على القفل الجديد حصراً."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import time

LOCK = '09b43bec1afab26d2a9c42dedfd50d73063fa7d4'
TREE = 'fe70890b73d2f2e6a868413b1dc54b8bdadbeade'
RT = 'eb3135565a8670cced3f6bbca4dbf7b014c45634'
BINARY = 'a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f'
MANIFEST = 'd64a8ca5252b3e21f1da39ac225a600a3ca2702a64675ace8166a03ed9675f34'
PREP_HEAD = '3ce7f9c690d441e0a17fe702ded43205a0857dcb'
P = Path('prepared/stage23_replay_mutant_prepare')
E = Path('evidence/native')
LIMIT = 2 * 1024**3
TIMEOUT = 600
_DIGEST = {
    'fresh_replay': 'da5cc6b26f3d62aa8baab38af0d885d9a9e1b9d0b93eed156357f18f5410ebac',
    'interleaving': '54247a4d5c80610c442249e197affff696d3408c137061783bb05a6bf9a9d768',
    'mutant_swap': '8dea050eb68ccf3db98db115ab3b394e8b96a237cc5d980095a0cbdfdf66a990',
    'mutant_skip_batches_result': '5504455ec4fe519c00a669c841e0d42f2be3e1bc751a27017c8c306dbe928e72',
    'mutant_identity_order': 'ee1040097e2a2be35e34bf9171f165d5693bd627332df3dbb1cce47e365fac92',
}
_MUT = {
    'mutant_swap': (b'S23_BOWL_1_CELL_2', 1088, 42, 332, 45),
    'mutant_skip_batches_result': (b'S23_BOWL_1_CELL_1', 1087, 41, 15, 14),
    'mutant_identity_order': (b'S23_ORDER_1', 1209, 34, 6, 1),
}


def expected_streams(name, argv_path, program, interleave_delta=None):
    """أعِد ثلاثية الخروج والتدفقين المتوقعة. استعمل مسار وسيطة المفسر كما هو."""
    if hashlib.sha256(program).hexdigest() != _DIGEST[name]:
        raise ValueError('تغيّرت بايتات البرنامج')
    if name in _MUT:
        marker, ln, col, want, wrong = _MUT[name]
        token = b'"' + marker + b'"0 0/]?'
        line = program.split(b'\n')[ln - 1]
        if (program.count(token) != 1 or not line.endswith(token)
                or line.index(b'/') + 1 != col
                or b'r;' + str(want).encode() + b'-0=~[' + token not in line):
            raise ValueError('تغيّر موضع فحص الطفرة أو شرطه')
        err = (os.fsencode(argv_path) + b':%d:%d: error: divide by zero\n' % (ln, col)
               + line + b'\n' + b' ' * (col - 1) + b'^\n')
        return 1, marker, err
    heap = 73235460
    if name == 'interleaving':
        if type(interleave_delta) is not int or not 0 < interleave_delta < (1 << 31) - heap:
            raise ValueError('يلزم فرق التخصيص من المسبار المستقل')
        heap += interleave_delta
    out = b'S23_HEAP_BITS_LSB=' + format(heap, 'b')[::-1].encode() + b';S23_FULL_PATH_OK'
    return 0, out, b''


def cheap_probe(fresh: bytes, inter: bytes) -> bytes:
    """اعزل النداءين الرخيصين واترك برنامجي القبول دون تعديل."""
    assert hashlib.sha256(fresh).hexdigest() == "da5cc6b26f3d62aa8baab38af0d885d9a9e1b9d0b93eed156357f18f5410ebac"
    assert hashlib.sha256(inter).hexdigest() == "54247a4d5c80610c442249e197affff696d3408c137061783bb05a6bf9a9d768"
    start = b"\nz;x:\n1_a;!\n8a;!\n"
    assert fresh.count(start) == 1
    i = fresh.index(start) + 1
    src = fresh[:i]
    body, emit, drain, empty = fresh[i:].rsplit(b"\n", 3)
    body += b"\n"
    assert empty == b"" and drain == b"[z;0>][%z;1-z:]#"
    assert emit.startswith(b'z;r:"S23_HEAP_BITS_LSB="') and emit.endswith(b'";S23_FULL_PATH_OK"')
    assert inter.startswith(src) and inter.endswith(emit + b"\n" + drain + b"\n")
    assert inter.count(body) == 1 and body.count(b"b;40h;!!o:") == 1
    first, second = inter[i:-(len(emit) + len(drain) + 2)].split(body)
    assert first.count(b"e;34h;!!d:") == second.count(b"m;34h;!!p:") == 1
    assert (first + second).count(b"S23_INTER_") == 37
    # تطبع الإطارات الثلاثة البتات دون تغيير z أو k أو تخصيص خلايا جديدة.
    report = emit.replace(b"S23_HEAP_BITS_LSB=", b"S23_PROBE=").replace(b";S23_FULL_PATH_OK", b";") + b"\n"
    probe = src + report + first + report + second + report + drain + b"\n"
    assert probe.replace(report, b"", 1).replace(report, body, 1).replace(report, emit + b"\n", 1) == inter
    return probe


def cheap_measurements(out: bytes) -> dict:
    """يستدعى بعد فحص الخروج والتوقيت والموارد وفراغ الخطأ المعياري."""
    frame = rb"S23_PROBE=([01]{1,31});"
    match = re.fullmatch(frame * 3, out)
    assert match is not None and all(bits.endswith(b"1") for bits in match.groups())
    z0, z1, z2 = (int(bits[::-1], 2) for bits in match.groups())
    # وسيطة، إطار، خلية طول، ستة عناصر، ومقبض محفوظ.
    assert z0 == 41 and z2 - z1 == z1 - z0 == 1 + 22 + 1 + 6 + 1
    return dict(heap_samples=[z0, z1, z2], cheap_deltas=[z1 - z0, z2 - z1],
                delta=z2 - z0, interleaving_heap_expected=73235460 + (z2 - z0))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def verify_prepared():
    # تثبيت البيان أولاً، ثم مطابقة جميع ملفاته وشجرة المصدر الفعلية.
    manifest = (P / 'SHA256SUMS').read_bytes()
    assert sha(manifest) == MANIFEST
    files = {s: h for h, s in (line.split('  ./') for line in manifest.decode().splitlines())}
    assert len(files) == 13
    assert {str(f.relative_to(P)) for f in P.rglob('*') if f.is_file()} == set(files) | {'SHA256SUMS'}
    for name, digest in files.items():
        assert sha((P / name).read_bytes()) == digest
    r = json.loads((P / 'receipt.json').read_bytes())
    assert (r['project_id'], r['source_pin'], r['runtime_pin']) == ('PC-BRANCH-FALSE-ARABIC', LOCK, RT)
    assert (r['workflow_head'], r['run_id'], r['attempt']) == (PREP_HEAD, '48978014988', '1')
    assert (r['timeout_seconds'], r['address_space_limit_bytes']) == (TIMEOUT, LIMIT)
    assert r['fresh_replay_processes'] == 2 and not r['native_executed'] and not r['stage_acceptance']
    assert len(r['source_sha256']) == 6
    for name, digest in r['source_sha256'].items():
        data = (P / 'source' / name).read_bytes()
        assert sha(data) == digest and data == Path(name).read_bytes()
        assert data == subprocess.check_output(['git','show',LOCK+':'+name], timeout=15)
    assert len(r['entries']) == 5 and {e['name'] for e in r['entries']} == set(_DIGEST)
    for e in r['entries']:
        name = e['name']
        data = (P / (name+'.false')).read_bytes()
        assert sha(data) == e['program_sha256'] == _DIGEST[name]
        assert e['assertions_prepared'] == (183 if name == 'interleaving' else 146)
        assert data.count(b'"S23_') == e['assertions_prepared'] + 7 + 1
        if name in _MUT:
            m, _, _, good, bad = _MUT[name]
            assert e['expected_first_numeric_mismatch'] == dict(marker=m.decode(),expected=good,wrong=bad)
            expected_streams(name, 'program.false', data)
        else:
            assert e['expected_first_numeric_mismatch'] is None
    return r


def process(label, data, expected, timeout=TIMEOUT):
    import resource
    def limits():
        resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    case = E / label
    case.mkdir()
    path = case / 'program.false'
    path.write_bytes(data)
    goal = expected(path)
    if goal is not None:
        (case/'expected.stdout').write_bytes(goal[1])
        (case/'expected.stderr').write_bytes(goal[2])
    timing = case / 'time.txt'
    cmd = ['/usr/bin/time','-v','-o',str(timing),'stdbuf','-o0','-e0','upstream/false_int','-e',str(path)]
    started = time.monotonic()
    timed_out = False
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
                          preexec_fn=limits) as proc:
        try:
            out, err = proc.communicate(timeout=max(0, timeout-(time.monotonic()-started)))
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            out, err = proc.communicate(timeout=5)
        elapsed = time.monotonic()-started
        code = 124 if timed_out else proc.returncode
    (case/'stdout.txt').write_bytes(out)
    (case/'stderr.txt').write_bytes(err)
    (case/'exit_code.txt').write_text(str(code)+'\n')
    raw = timing.read_text() if timing.exists() else ''
    match = re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)', raw)
    rss = int(match[1]) if match else 0
    bounded = not timed_out and elapsed <= timeout and 0 < rss <= LIMIT//1024
    passed = bounded and ((code, out, err) == goal if goal is not None else code == 0 and not err)
    rec = dict(label=label,pid=proc.pid,exit_code=code,elapsed_seconds=elapsed,peak_rss_kib=rss,
               timed_out=timed_out,timeout_seconds=timeout,address_space_limit_bytes=LIMIT,
               program_sha256=sha(data),stdout_sha256=sha(out),stderr_sha256=sha(err),
               passed=False)
    dump(case/'receipt.json', rec)
    if goal is None:
        assert passed and label == 'probe'
        rec.update(cheap_measurements(out))
    elif goal[0] == 0:
        rec['heap_cells'] = int(goal[1].split(b'=')[1].split(b';')[0][::-1],2) if passed else None
    rec['passed'] = passed
    dump(case/'receipt.json', rec)
    print(json.dumps(rec), flush=True)
    assert passed, label
    return rec, (code, out, err)


def main():
    if not __debug__:
        raise RuntimeError('يلزم تفعيل التأكيدات')
    env = os.environ
    name = env['CASE_NAME']
    assert name in _DIGEST and env['GITHUB_RUN_ATTEMPT'] == '1'
    assert env['GITHUB_REF'] == 'refs/heads/FALSE+العربية' and env['GITHUB_EVENT_NAME'] == 'push'
    assert env['SOURCE_PIN'] == LOCK and env['RUNTIME_PIN'] == RT
    assert subprocess.check_output(['git','rev-parse','HEAD','HEAD^{tree}']).decode().splitlines() == [LOCK,TREE]
    assert (E/'runtime_observed.txt').read_text().strip() == RT
    assert sha(Path('upstream/false_int').read_bytes()) == BINARY
    r = verify_prepared()
    for src in ['receipt.json','SHA256SUMS','expected.json']:
        shutil.copyfile(P/src,E/('prepared_'+src))
    entry = next(e for e in r['entries'] if e['name'] == name)
    data = (P/(name+'.false')).read_bytes()
    report = dict(project_id=r['project_id'],source_pin=LOCK,source_tree=TREE,runtime_pin=RT,
                  runtime_sha256=BINARY,workflow_head=env['GITHUB_SHA'],run_id=env['GITHUB_RUN_ID'],
                  attempt=env['GITHUB_RUN_ATTEMPT'],preparation_run=48978014988,preparation_artifact=16617709949,
                  preparation_manifest_sha256=MANIFEST,entry=entry,results=[],passed=False,
                  retained_heap_double_full_assessed=False,stage_acceptance=False)
    dump(E/'receipt.json',report)
    delta = None
    if name == 'interleaving':
        probe = cheap_probe((P/'fresh_replay.false').read_bytes(), data)
        assert sha(probe) == 'c65a8db0259ed422af2ff9e2741993d38c59c54f688ce738fb2d44fc70974dc4'
        report['probe'], _ = process('probe', probe, lambda _: None, 15)
        delta = report['probe']['delta']
        dump(E/'receipt.json',report)
    previous = None
    for i in range(2 if name == 'fresh_replay' else 1):
        rec, actual = process(str(i+1), data, lambda path: expected_streams(name,path,data,delta))
        report['results'].append(rec)
        dump(E/'receipt.json',report)
        if previous is not None:
            assert actual == previous
            assert rec['pid'] != report['results'][0]['pid']
        previous = actual
    report['passed'] = True
    dump(E/'receipt.json',report)


if __name__ == '__main__':
    main()
