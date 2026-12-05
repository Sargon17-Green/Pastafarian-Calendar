#!/usr/bin/env python3
"""Build a temporary alias-safe WAT copy and run bounded B03 QA."""
import argparse, hashlib, json, os, pathlib, signal, subprocess, sys, time
import stage02_b03_signed_year_oracle as base
print('B03_ALIAS_SAFE_RUNNER_IMPORT_OK', flush=True)

SRC = pathlib.Path('oracle/normative_calendar_wide.wat')
SRC_BLOB = '70267bb5730678f81d6138a2224d6b8d9a193eb8'
TMP7 = '  (global $TMP7 i32 (i32.const 4608))'
TMP8 = TMP7 + '\n  ;; QA-only scratch cell in the reserved gap.\n  (global $TMP8 i32 (i32.const 4672))'
OLD = '  (func $r_add_small (param $dst i32) (param $a i32) (param $x i32) (call $from_u64 (global.get $TMP1) (i64.extend_i32_u (local.get $x))) (call $r_add (local.get $dst) (local.get $a) (global.get $TMP1)))'
NEW = '  (func $r_add_small (param $dst i32) (param $a i32) (param $x i32) (call $from_u64 (global.get $TMP8) (i64.extend_i32_u (local.get $x))) (call $r_add (local.get $dst) (local.get $a) (global.get $TMP8)))'
EXPORTS = r'''
  (func (export "qa_prepare_initial_bowls_fixture") (param $c i64) (param $t i64)
    (call $init_m) (call $build_stones)
    (call $work_counts_fixture (local.get $c) (local.get $t))
    (call $build_hidden) (call $build_visible) (call $initial_bowls))
  (func (export "qa_apply_drops") (call $apply_drops))
  (func (export "qa_post_stir12") (call $post_stir12))
  (func (export "qa_selector_probe") (param $bowlId i32) (param $seal i32) (param $n i32) (result i32 i32)
    (local $direction i32) (local $rank i32)
    (local.set $direction (call $ask (local.get $bowlId) (local.get $seal) (global.get $TMP4)))
    (local.set $rank (call $choose_small_n (global.get $TMP4) (local.get $direction) (local.get $n)))
    (local.get $direction) (local.get $rank))
  (func (export "qa_first_ptr") (result i32) (global.get $TMP4))
  (func (export "qa_next46") (param $bowlId i32) (result i32) (call $next46 (local.get $bowlId)))
  (func (export "qa_year_new") (param $number i32) (param $openIdx i32) (param $closeIdx i32)
    (param $openDay i32) (param $closeDay i32) (result i32)
    (call $year_new (local.get $number) (local.get $openIdx) (local.get $closeIdx) (local.get $openDay) (local.get $closeDay)))
  (func (export "qa_year_matches") (param $record i32) (param $number i32) (param $openIdx i32) (param $closeIdx i32)
    (param $openDay i32) (param $closeDay i32) (result i32)
    (i32.and (i32.eqz (call $w_cmp (call $year_number (local.get $record)) (local.get $number)))
      (i32.and (i32.eqz (call $w_cmp (call $year_open_idx (local.get $record)) (local.get $openIdx)))
        (i32.and (i32.eqz (call $w_cmp (call $year_close_idx (local.get $record)) (local.get $closeIdx)))
          (i32.and (i32.eqz (call $w_cmp (call $year_open_day (local.get $record)) (local.get $openDay)))
            (i32.eqz (call $w_cmp (call $year_close_day (local.get $record)) (local.get $closeDay))))))))
  (func (export "qa_year_contains") (param $record i32) (param $day i32) (result i32)
    (call $year_interval_contains (local.get $record) (local.get $day)))
  (func (export "qa_year_number_ptr") (param $r i32) (result i32) (call $year_number (local.get $r)))
  (func (export "qa_year_open_idx_ptr") (param $r i32) (result i32) (call $year_open_idx (local.get $r)))
  (func (export "qa_year_close_idx_ptr") (param $r i32) (result i32) (call $year_close_idx (local.get $r)))
  (func (export "qa_year_open_day_ptr") (param $r i32) (result i32) (call $year_open_day (local.get $r)))
  (func (export "qa_year_close_day_ptr") (param $r i32) (result i32) (call $year_close_day (local.get $r)))
  (func (export "qa_wide_equal") (param $a i32) (param $b i32) (result i32)
    (i32.eqz (call $w_cmp (local.get $a) (local.get $b))))
'''

def sha(b): return hashlib.sha256(b).hexdigest()
def once(s, a, b, name):
    if s.count(a) != 1: raise RuntimeError(f'{name}: expected one match, got {s.count(a)}')
    return s.replace(a, b, 1)

def bowls(w, t):
    a, b = base.day_id(w), base.day_id(t); d = abs(w-t)+1; c = a+b
    v = 1 if t<w else 2 if t==w else 3
    return [base.keep((a+(i+1)*b+d+c+v+p*p)**2+i+1) for i,p in enumerate((17,19,23,29,31,37))]

def selector(bs, order, bid, seal, n):
    nxt = order[(order.index(bid)+1)%6]
    first = base.keep((bs[bid-1]+seal+181)**2+179*bs[nxt-1]+seal)
    parity = base.keep((first+seal+194)**2+193*first+197*bs[5]); direction = 1 if parity%2 else -1
    lim, x, steps = base.M-base.M%n, first, 0
    while x>lim:
        x = (1 if x==base.M else x+1) if direction>0 else (base.M if x==1 else x-1)
        steps += 1
        if steps>922: raise RuntimeError('selector rejection bound exceeded')
    rank = x%n or n
    if bid==1: assert rank-1==base.select(0,0,seal,n)
    return dict(bowl_id=bid,seal=seal,n=n,next_bowl=nxt,first=str(first),direction=direction,rank=rank,rejection_steps=steps)

def expected(out):
    c = base.ANCHOR
    pairs = [
        ('asked_before_work', 0, -1),
        ('equal', 0, 0),
        ('asked_after_work', 0, 1),
        ('swapped_arguments', 1, 0),
    ]
    inputs = [
        dict(label=label, work_day=c + work, asked_day=c + asked,
             initial_bowls=list(map(str, bowls(work, asked))))
        for label, work, asked in pairs
    ]
    bs, ord0 = base.sauce(0, 0)
    order = [x + 1 for x in ord0]
    specs = [
        (1, 1, 922), (2, 10, 921), (3, 11, 320), (4, 37, 127),
        (5, 127, 17), (6, 922, 2), (1, 1, 1), (6, 11, 922),
    ]
    sels = [selector(bs, order, *spec) for spec in specs]

    oracle = subprocess.run(
        [sys.executable, 'tests/stage02_b03_signed_year_oracle.py',
         '--steps', '5001', '--all', '--directional'],
        check=True, capture_output=True, text=True, timeout=120,
    )
    (out / 'year-oracle.jsonl').write_text(oracle.stdout)
    (out / 'year-oracle.stderr').write_text(oracle.stderr)

    years = {}
    forward = {}
    backward = {}
    traversal_records = []
    for line in oracle.stdout.splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if 'step' in item and 'open_index' in item and int(item['step']) < 28:
            step = int(item['step'])
            if step != len(traversal_records):
                raise RuntimeError('nonsequential independent traversal oracle record')
            traversal_records.append({
                'step': step,
                **{field: int(item[field]) for field in
                   ('year', 'open_index', 'close_index', 'open_day', 'close_day', 'length')}
            })
        kind = item.get('kind')
        if kind == 'FORWARD_SEAL11_ORACLE':
            key = item['source_year']
            if key in forward:
                raise RuntimeError('duplicate forward oracle source year')
            forward[key] = item
        elif kind == 'BACKWARD_SEAL12_ORACLE':
            key = item['source_year']
            if key in backward:
                raise RuntimeError('duplicate backward oracle source year')
            backward[key] = item
        if item.get('year') in ('5000', '1', '0', '-1') and 'open_index' in item:
            key = item['year']
            if key in years:
                raise RuntimeError('duplicate independent year record: ' + key)
            years[key] = {
                field: int(item[field])
                for field in ('year', 'open_index', 'close_index',
                              'open_day', 'close_day', 'length')
            }

    if set(years) != {'5000', '1', '0', '-1'}:
        raise RuntimeError('missing anchor/signed year records: ' + repr(sorted(years)))
    anchor = years.pop('5000')
    expected_anchor = {
        'year': 5000,
        'open_index': -4,
        'close_index': 4,
        'open_day': -15057703,
        'close_day': -15053459,
        'length': 4244,
    }
    if anchor != expected_anchor:
        raise RuntimeError('independent anchor record differs from pinned boundary: ' + repr(anchor))

    if years['0']['close_index'] != years['1']['open_index'] or years['0']['close_day'] != years['1']['open_day']:
        raise RuntimeError('year 0/1 backward-chain boundary mismatch')
    if years['-1']['close_index'] != years['0']['open_index'] or years['-1']['close_day'] != years['0']['open_day']:
        raise RuntimeError('year -1/0 backward-chain boundary mismatch')

    if set(forward) != {'1', '0', '-1'}:
        raise RuntimeError('missing forward seal-11 probes: ' + repr(sorted(forward)))
    for key, probe in forward.items():
        record = probe['record']
        source = years[key]
        if not (
            probe['seal'] == 11
            and 1 <= probe['rank_1based'] <= probe['candidate_count']
            and record['year'] == source['year'] + 1
            and record['open_index'] == source['close_index']
            and record['open_day'] == source['close_day']
            and 252 <= record['length'] <= 5778
            and record['close_index'] - record['open_index'] >= 6
        ):
            raise RuntimeError('invalid forward seal-11 oracle record: ' + key)

    if set(backward) != {'1', '0'}:
        raise RuntimeError('missing backward seal-12 probes: ' + repr(sorted(backward)))
    for key, probe in backward.items():
        record = probe['record']
        source = years[key]
        target_year = str(source['year'] - 1)
        if not (
            probe['seal'] == 12
            and 1 <= probe['rank_1based'] <= probe['candidate_count']
            and record['year'] == source['year'] - 1
            and record['close_index'] == source['open_index']
            and record['close_day'] == source['open_day']
            and 252 <= record['length'] <= 5778
            and record['close_index'] - record['open_index'] >= 6
        ):
            raise RuntimeError('invalid backward seal-12 oracle record: ' + key)
        if record != years[target_year]:
            raise RuntimeError('backward directional record differs from sequential oracle chain: ' + key)

    if len(traversal_records) != 28:
        raise RuntimeError('expected 28 independent traversal records, got ' + str(len(traversal_records)))
    for step, record in enumerate(traversal_records):
        if record['step'] != step or record['year'] != 5000 - step:
            raise RuntimeError('independent traversal year/step mismatch at ' + str(step))
        if not (252 <= record['length'] <= 5778
                and record['close_index'] - record['open_index'] >= 6
                and record['close_day'] - record['open_day'] == record['length']):
            raise RuntimeError('independent traversal bounds mismatch at ' + str(step))
        if step:
            newer = traversal_records[step - 1]
            if (record['close_index'] != newer['open_index']
                    or record['close_day'] != newer['open_day']):
                raise RuntimeError('independent traversal continuity mismatch at ' + str(step))

    data = dict(
        scope='INDEPENDENT_FIXED_WORK_DAY_SAUCE_SELECTOR_AND_YEAR_BOUNDARIES',
        work_day=c,
        input_probes=inputs,
        foundation_sauce=dict(
            initial_bowls=list(map(str, bowls(0, 0))),
            final_bowls=list(map(str, bs)),
            order46=order,
        ),
        selector_probes=sels,
        year_boundaries=dict(
            anchor=anchor,
            records=years,
            forward_seal11=forward,
            backward_seal12=backward,
        ),
        traversal_differential=dict(
            scope='FIRST_28_YEARS_FROM_YEAR_5000_BACKWARD',
            direction='wide_previous_year / Scroll seal 12',
            oracle_source_commit='73a3ff88d34133a002f9bf6151fcdf3452b7b777',
            oracle_source_blob='291353f4e5a83bb3d958b7f98e32040ee00b9f8a',
            record_count=len(traversal_records),
            records=traversal_records,
        ),
    )
    (out / 'expected.json').write_text(
        json.dumps(data, separators=(',', ':'), sort_keys=True) + '\n'
    )
    return data

def prepare_impl(out):
    print('PREPARE_STEP=read-source', flush=True)
    raw=SRC.read_bytes()
    print('PREPARE_STEP=read-git-blob', flush=True)
    blob=subprocess.check_output(['git','rev-parse',f'HEAD:{SRC.as_posix()}'],text=True).strip()
    print('PREPARE_BLOB='+blob, flush=True)
    if blob!=SRC_BLOB: raise RuntimeError(f'locked WAT blob mismatch: {blob}')
    s=raw.decode()
    print('PREPARE_SOURCE_UTF8_OK', flush=True)
    print('PREPARE_SCRATCH_CHECK='+json.dumps({'tmp8_present':'$TMP8' in s,'address_4672_present':'(i32.const 4672)' in s,'tmp7_count':s.count(TMP7),'r_add_small_count':s.count(OLD)}), flush=True)
    if '$TMP8' in s or '(i32.const 4672)' in s: raise RuntimeError('TMP8 address already used')
    s=once(s,TMP7,TMP8,'TMP8 declaration')
    print('PREPARE_TMP8_DECLARATION_OK', flush=True)
    s=once(s,OLD,NEW,'r_add_small scratch fix')
    print('PREPARE_ALIAS_FIX_OK', flush=True)
    if not s.rstrip().endswith(')'): raise RuntimeError('unexpected WAT module close')
    patched=s.rstrip()[:-1]+'\n'+EXPORTS+'\n)\n'
    (out/'qa_alias_safe.wat').write_text(patched)
    print('PREPARE_WAT_WRITTEN', flush=True)
    receipt=dict(project_id='PC-BRANCH-WAT-SPANISH',scope='TEMPORARY_QA_COPY_ONLY',source_git_blob=blob,source_sha256=sha(raw),
      patched_copy_sha256=sha(patched.encode()),r_add_small_change='TMP1 -> TMP8 at 4672; original source unchanged',
      call_sites=16,sole_alias='initial_bowls line 464: operand a is TMP1',other_call_sites='15 non-aliasing; dst==a uses r_add TMP0 intermediate',
      independent_native_year_records=28,oracle_source_commit='73a3ff88d34133a002f9bf6151fcdf3452b7b777')
    (out/'prepare-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n'); print(json.dumps(receipt,separators=(',',':')))

def prepare(out):
    try:
        prepare_impl(out)
    except BaseException as exc:
        message = type(exc).__name__ + ': ' + str(exc)
        try:
            (out/'prepare-error.txt').write_text(message + '\n')
        except Exception:
            pass
        print('PREPARE_ERROR=' + message, file=sys.stderr, flush=True)
        raise

def rss(pid):
    try:
        for line in pathlib.Path(f'/proc/{pid}/status').read_text().splitlines():
            if line.startswith('VmRSS:'): return int(line.split()[1])*1024
    except (FileNotFoundError,ProcessLookupError,PermissionError): pass
    return None

def execute(out):
    expected(out); wasm=out/'qa_alias_safe.wasm'
    if not wasm.is_file(): raise RuntimeError('QA WASM missing')
    cmd=['node','--max-old-space-size=256','tests/stage02_b03_alias_safe_qa.mjs',str(wasm),str(out/'expected.json')]
    so,se=out/'stdout.jsonl',out/'stderr.txt'; start=time.monotonic(); deadline=start+300; cap=1024**3; peak=0; timeout=False; over=False
    with so.open('w') as stdout,se.open('w') as stderr:
        p=subprocess.Popen(cmd,stdout=stdout,stderr=stderr,start_new_session=True,text=True)
        while p.poll() is None:
            n=rss(p.pid)
            if n is not None:
                peak=max(peak,n)
                if n>cap: over=True
            if over or time.monotonic()>deadline:
                timeout=not over
                try: os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                break
            time.sleep(.05)
        try: rc=p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try: os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError: pass
            rc=p.wait()
    rec=dict(project_id='PC-BRANCH-WAT-SPANISH',native_executed=True,exit_code=rc,elapsed_seconds=round(time.monotonic()-start,6),
      watchdog_seconds=300,rss_limit_bytes=cap,peak_sampled_rss_bytes=peak,timed_out=timeout,rss_limit_exceeded=over,
      oracle_sha256=sha((out/'expected.json').read_bytes()),stdout_sha256=sha(so.read_bytes()),stderr_sha256=sha(se.read_bytes()))
    (out/'execution-receipt.json').write_text(json.dumps(rec,indent=2)+'\n'); print(json.dumps(rec,separators=(',',':')))
    if rc or timeout or over: raise RuntimeError(f'Native QA failed: rc={rc}, timeout={timeout}, rss={over}')

def main():
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=('prepare','execute')); p.add_argument('evidence_dir'); a=p.parse_args()
    out=pathlib.Path(a.evidence_dir); out.mkdir(parents=True,exist_ok=True); (prepare if a.mode=='prepare' else execute)(out)
if __name__=='__main__': main()
