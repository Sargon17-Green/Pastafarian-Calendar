#!/usr/bin/env python3
"""Prepare and run an isolated, QA-only alias-safe copy of the locked WAT."""
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, signal, subprocess, sys, time

import stage02_b03_signed_year_oracle as base

SOURCE_PATH = pathlib.Path("oracle/normative_calendar_wide.wat")
SOURCE_GIT_BLOB = "70267bb5730678f81d6138a2224d6b8d9a193eb8"
TMP7_DECL = "  (global $TMP7 i32 (i32.const 4608))"
TMP8_DECLS = TMP7_DECL + "\n  ;; QA-only dedicated scratch cell; reserved gap before static tables at 8192.\n  (global $TMP8 i32 (i32.const 4672))"
OLD_R_ADD_SMALL = "  (func $r_add_small (param $dst i32) (param $a i32) (param $x i32) (call $from_u64 (global.get $TMP1) (i64.extend_i32_u (local.get $x))) (call $r_add (local.get $dst) (local.get $a) (global.get $TMP1)))"
NEW_R_ADD_SMALL = "  (func $r_add_small (param $dst i32) (param $a i32) (param $x i32) (call $from_u64 (global.get $TMP8) (i64.extend_i32_u (local.get $x))) (call $r_add (local.get $dst) (local.get $a) (global.get $TMP8)))"
QA_EXPORTS = r'''
  ;; QA-only exports. These exist only in the generated temporary module.
  (func (export "qa_prepare_initial_bowls_fixture") (param $c i64) (param $t i64)
    (call $init_m)
    (call $build_stones)
    (call $work_counts_fixture (local.get $c) (local.get $t))
    (call $build_hidden)
    (call $build_visible)
    (call $initial_bowls))
  (func (export "qa_apply_drops") (call $apply_drops))
  (func (export "qa_post_stir12") (call $post_stir12))
  (func (export "qa_selector_probe")
    (param $bowlId i32) (param $seal i32) (param $n i32) (result i32 i32)
    (local $direction i32) (local $rank i32)
    (local.set $direction (call $ask (local.get $bowlId) (local.get $seal) (global.get $TMP4)))
    (local.set $rank (call $choose_small_n (global.get $TMP4) (local.get $direction) (local.get $n)))
    (local.get $direction)
    (local.get $rank))
  (func (export "qa_first_ptr") (result i32) (global.get $TMP4))
  (func (export "qa_next46") (param $bowlId i32) (result i32)
    (call $next46 (local.get $bowlId)))
  (func (export "qa_year_new")
    (param $number i32) (param $openIdx i32) (param $closeIdx i32)
    (param $openDay i32) (param $closeDay i32) (result i32)
    (call $year_new (local.get $number) (local.get $openIdx) (local.get $closeIdx)
      (local.get $openDay) (local.get $closeDay)))
  (func (export "qa_year_matches")
    (param $record i32) (param $number i32) (param $openIdx i32) (param $closeIdx i32)
    (param $openDay i32) (param $closeDay i32) (result i32)
    (i32.and
      (i32.eqz (call $w_cmp (call $year_number (local.get $record)) (local.get $number)))
      (i32.and
        (i32.eqz (call $w_cmp (call $year_open_idx (local.get $record)) (local.get $openIdx)))
        (i32.and
          (i32.eqz (call $w_cmp (call $year_close_idx (local.get $record)) (local.get $closeIdx)))
          (i32.and
            (i32.eqz (call $w_cmp (call $year_open_day (local.get $record)) (local.get $openDay)))
            (i32.eqz (call $w_cmp (call $year_close_day (local.get $record)) (local.get $closeDay))))))))
  (func (export "qa_year_contains") (param $record i32) (param $day i32) (result i32)
    (call $year_interval_contains (local.get $record) (local.get $day)))
  (func (export "qa_year_open_day_ptr") (param $record i32) (result i32)
    (call $year_open_day (local.get $record)))
  (func (export "qa_year_close_day_ptr") (param $record i32) (result i32)
    (call $year_close_day (local.get $record)))
  (func (export "qa_wide_equal") (param $a i32) (param $b i32) (result i32)
    (i32.eqz (call $w_cmp (local.get $a) (local.get $b))))
'''


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"expected exactly one {label} occurrence, got {count}")
    return text.replace(old, new, 1)


def initial_bowls(work_offset: int, asked_offset: int) -> list[int]:
    a, b = base.day_id(work_offset), base.day_id(asked_offset)
    d, c = abs(work_offset - asked_offset) + 1, a + b
    v = 1 if asked_offset < work_offset else 2 if asked_offset == work_offset else 3
    return [base.keep((a + (i + 1) * b + d + c + v + p * p) ** 2 + i + 1)
            for i, p in enumerate((17, 19, 23, 29, 31, 37))]


def selector_probe(bowls: list[int], order46: list[int], bowl_id: int, seal: int, n: int) -> dict:
    next_bowl = order46[(order46.index(bowl_id) + 1) % 6]
    first = base.keep((bowls[bowl_id - 1] + seal + 181) ** 2 + 179 * bowls[next_bowl - 1] + seal)
    parity = base.keep((first + seal + 194) ** 2 + 193 * first + 197 * bowls[5])
    direction = 1 if parity % 2 else -1
    limit, value, steps = base.M - (base.M % n), first, 0
    while value > limit:
        value = (1 if value == base.M else value + 1) if direction > 0 else (base.M if value == 1 else value - 1)
        steps += 1
        if steps > 922:
            raise RuntimeError("selector rejection loop exceeded the normative small-N bound")
    rank = value % n or n
    if bowl_id == 1:
        assert rank - 1 == base.select(0, 0, seal, n)
    return {"bowl_id": bowl_id, "seal": seal, "n": n, "next_bowl": next_bowl,
            "first": str(first), "direction": direction, "rank": rank, "rejection_steps": steps}


def make_expected(evidence: pathlib.Path) -> dict:
    c = base.ANCHOR
    pairs = [("asked_before_work", 0, -1), ("equal", 0, 0),
             ("asked_after_work", 0, 1), ("swapped_arguments", 1, 0)]
    inputs = [{"label": label, "work_day": c + w, "asked_day": c + t,
               "initial_bowls": [str(x) for x in initial_bowls(w, t)]}
              for label, w, t in pairs]
    bowls, order0 = base.sauce(0, 0)
    order46 = [x + 1 for x in order0]
    specs = [(1, 1, 922), (2, 10, 921), (3, 11, 320), (4, 37, 127),
             (5, 127, 17), (6, 922, 2), (1, 1, 1), (6, 11, 922)]
    selectors = [selector_probe(bowls, order46, *s) for s in specs]

    oracle = subprocess.run(
        [sys.executable, "tests/stage02_b03_signed_year_oracle.py", "--steps", "5001"],
        check=True, capture_output=True, text=True, timeout=120,
    )
    (evidence / "year-oracle.jsonl").write_text(oracle.stdout, encoding="utf-8")
    (evidence / "year-oracle.stderr").write_text(oracle.stderr, encoding="utf-8")
    boundaries = {}
    for line in oracle.stdout.splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        year = item.get("year")
        if year in ("1", "0", "-1") and "open_index" in item:
            boundaries[year] = {k: int(item[k]) for k in
                ("year", "open_index", "close_index", "open_day", "close_day", "length")}
    if set(boundaries) != {"1", "0", "-1"}:
        raise RuntimeError(f"independent oracle omitted signed boundary years: {sorted(boundaries)}")
    if boundaries["0"]["close_day"] != boundaries["1"]["open_day"]:
        raise RuntimeError("independent year 0/1 close-open boundary mismatch")
    if boundaries["-1"]["close_day"] != boundaries["0"]["open_day"]:
        raise RuntimeError("independent year -1/0 close-open boundary mismatch")

    payload = {
        "scope": "INDEPENDENT_FIXED_WORK_DAY_SAUCE_SELECTOR_AND_YEAR_BOUNDARIES",
        "work_day": c,
        "input_probes": inputs,
        "foundation_sauce": {"initial_bowls": [str(x) for x in initial_bowls(0, 0)],
                             "final_bowls": [str(x) for x in bowls], "order46": order46},
        "selector_probes": selectors,
        "year_boundaries": {"records": boundaries},
    }
    path = evidence / "expected.json"
    path.write_text(json.dumps(payload, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")
    return payload


def prepare(evidence: pathlib.Path) -> None:
    source = SOURCE_PATH.read_bytes()
    source_sha = sha256(source)
    git_blob = subprocess.check_output(["git", "rev-parse", f"HEAD:{SOURCE_PATH.as_posix()}"], text=True).strip()
    if git_blob != SOURCE_GIT_BLOB:
        raise RuntimeError(f"locked source Git blob mismatch: {git_blob}")
    text = source.decode("utf-8")
    if "$TMP8" in text or "(i32.const 4672)" in text:
        raise RuntimeError("reserved QA scratch cell already appears in locked source")
    text = replace_once(text, TMP7_DECL, TMP8_DECLS, "TMP8 declaration insertion")
    text = replace_once(text, OLD_R_ADD_SMALL, NEW_R_ADD_SMALL, "r_add_small scratch correction")
    stripped = text.rstrip()
    if not stripped.endswith(")"):
        raise RuntimeError("locked WAT does not end with the expected module close")
    patched = stripped[:-1] + "\n" + QA_EXPORTS + "\n)\n"
    (evidence / "qa_alias_safe.wat").write_text(patched, encoding="utf-8")
    receipt = {
        "project_id": "PC-BRANCH-WAT-SPANISH", "scope": "TEMPORARY_QA_COPY_ONLY",
        "source_path": str(SOURCE_PATH), "source_git_blob": git_blob, "source_sha256": source_sha,
        "patched_copy_sha256": sha256(patched.encode("utf-8")),
        "r_add_small_change": "TMP1 -> dedicated TMP8 at 4672; original source untouched",
        "call_site_audit": {"r_add_small_call_sites": 16,
            "alias_conflict": "initial_bowls line 464 passes TMP1 as operand a while r_add_small previously wrote x to TMP1",
            "other_call_sites": "the remaining 15 do not pass TMP1 as operand a; dst==a cases are safe through r_add's TMP0 intermediate"},
        "qa_exports": ["initial bowls", "apply drops", "post stir", "selector", "year record compare"],
    }
    (evidence / "prepare-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"kind": "QA_COPY_PREPARED", **receipt}, separators=(",", ":")))


def read_rss_bytes(pid: int) -> int | None:
    try:
        for line in pathlib.Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        return None
    return None


def execute(evidence: pathlib.Path) -> None:
    payload = make_expected(evidence)
    wasm = evidence / "qa_alias_safe.wasm"
    if not wasm.is_file():
        raise RuntimeError("compiled QA-only WASM module is missing")
    command = ["node", "--max-old-space-size=256", "tests/stage02_b03_alias_safe_qa.mjs", str(wasm), str(evidence / "expected.json")]
    stdout_path, stderr_path = evidence / "stdout.jsonl", evidence / "stderr.txt"
    started, deadline, cap, peak = time.monotonic(), time.monotonic() + 300, 1024 * 1024 * 1024, 0
    timed_out = rss_exceeded = False
    with stdout_path.open("w", encoding="utf-8") as out, stderr_path.open("w", encoding="utf-8") as err:
        proc = subprocess.Popen(command, stdout=out, stderr=err, start_new_session=True, text=True)
        while proc.poll() is None:
            rss = read_rss_bytes(proc.pid)
            if rss is not None:
                peak = max(peak, rss)
                if rss > cap:
                    rss_exceeded = True
                    try: os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError: pass
                    break
            if time.monotonic() > deadline:
                timed_out = True
                try: os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError: pass
                break
            time.sleep(0.05)
        try: rc = proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try: os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            rc = proc.wait()
    receipt = {"project_id": "PC-BRANCH-WAT-SPANISH", "native_executed": True,
        "command": command, "exit_code": rc, "elapsed_seconds": round(time.monotonic()-started, 6),
        "watchdog_seconds": 300, "rss_limit_bytes": cap, "peak_sampled_rss_bytes": peak,
        "timed_out": timed_out, "rss_limit_exceeded": rss_exceeded,
        "oracle_sha256": sha256((evidence / "expected.json").read_bytes()),
        "stdout_sha256": sha256(stdout_path.read_bytes()), "stderr_sha256": sha256(stderr_path.read_bytes())}
    (evidence / "execution-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"kind": "BOUNDED_NATIVE_EXECUTION", **receipt}, separators=(",", ":")))
    if rc != 0 or timed_out or rss_exceeded:
        raise RuntimeError(f"bounded Native QA failed: exit={rc}, timeout={timed_out}, rss_exceeded={rss_exceeded}")


def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("mode", choices=("prepare", "execute")); p.add_argument("evidence_dir")
    args = p.parse_args(); evidence = pathlib.Path(args.evidence_dir); evidence.mkdir(parents=True, exist_ok=True)
    (prepare if args.mode == "prepare" else execute)(evidence)

if __name__ == "__main__":
    main()
