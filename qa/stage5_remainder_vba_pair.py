#!/usr/bin/env python3
"""ਪੜਾਅ 5 ਦੀ ਵੱਖਰੀ ਬਾਕੀ-ਮਾਤਰ ਤੁਲਨਾ। ਦੋਵਾਂ ਵਿੱਚ ਇੱਕੋ VBA ਵਿਕਲਪ ਹੈ।"""
import argparse
import json
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import xml.etree.ElementTree as ET

import stage5_remainder_ab as q
import stage5_vba_error_control as control

ROOT = Path(__file__).resolve().parents[1]
BASIC = ROOT / "basic"
sys.path.insert(0, str(BASIC / "qa"))
import stage5_calendar_semantic_ci as s5

BASE = "ff7d758d78ef41c129f5fe01422ccccff0ef1e34"
TREE = "91423c7aa2fda4be8eb683c990817708f102ba3e"
SCOPE = "DECISION_11_REMAINDER_VBA_PAIR_QA_ONCE"
PINS = {
    **q.DEPS,
    "qa/stage5_remainder_ab.py": "ffd515d4e8a3eab51f34af1befc9a984cfdf13da",
    "qa/stage5_vba_error_control.py": "71abfafdb4ba1b764b01704e13215e6ddf2dd807",
    "qa/STAGE5_REMAINDER_ONLY_AB_CONTRACT_20261211.md": "3daed0c2db28541fb2f573f727621718549abca5",
    "qa/STAGE5_VBASUPPORT_REGRESSION_RESULT_20261212.md": "4592d09480e595a5b16cb883914e15c5ff682c35",
    "basic/Standard/BootstrapCore.xba": "85156102d380a482443d5b3436158b2d30272a7d",
    "basic/Standard/Fixtures.xba": "e8efffad7e4c5366780d8bf3e6428986430da429",
    **{"basic/" + p: h for p, h in s5.LOCKS.items()},
}
PROBE = r'''Private Function QAModCase(ByVal x As String, ByVal d As String) As String
    Dim result As String, rawCode As String, rawText As String
    On Error GoTo Failed
    result = BI_RegularMod(x, d)
    QAModCase = "OK:" & result
    Exit Function
Failed:
    rawCode = CStr(Err)
    rawText = Error$
    QAModCase = "ERR:" & rawCode & Chr(9) & rawText
End Function
'''
BATCH = q.PROBE[q.PROBE.index("Public Function QAModBatch("):]
RAW91 = "91\tObject variable not set."
ZERO = "ERR:9002\tE_MOD_ZERO"


def clones():
    original = (BASIC / "Standard/BigInt.xba").read_bytes()
    common = control.prepare(original, True).decode("utf-8")
    addition = "\n" + q.CANDIDATE + "\n" + PROBE + BATCH + "\n"
    a = common.replace(q.MARK, addition + q.MARK, 1)
    assert a.count(q.BEFORE) == 1 and q.AFTER not in a
    b = a.replace(q.BEFORE, q.AFTER, 1)
    assert b.count(q.AFTER) == 1 and b.replace(q.AFTER, q.BEFORE, 1) == a
    assert [(x, y) for x, y in zip(a.splitlines(), b.splitlines()) if x != y] == [(q.BEFORE, q.AFTER)]
    for arm in (a, b):
        assert arm.count(control.DIRECTIVE) == arm.count("ignored = absent.Name") == 1
        assert arm.count("Private Function QARemainderPositive(") == 1
        back = arm.replace(q.AFTER, q.BEFORE, 1).replace(addition + q.MARK, q.MARK, 1)
        assert back == common
        back = back.replace(control.DIRECTIVE, "", 1).replace("\n" + control.DETAIL + "\n" + q.MARK, q.MARK, 1)
        assert back.encode() == original
        ET.fromstring(arm)
    return original, a.encode(), b.encode()


def vectors():
    cases = q.cases()
    assert len(cases) == len(set(cases)) == 37
    assert [(x, d) for x, d in cases if int(d) == 0] == [("1", "0"), ("-1", "-0000"), ("0", "+0000")]
    raw = "\n".join(x + "\t" + d for x, d in cases)
    answers = [ZERO if int(d) == 0 else "OK:" + str(int(x) % abs(int(d))) for x, d in cases]
    return raw, "\n".join(answers) + "\n"


def static():
    for p, h in PINS.items():
        assert q.blob((ROOT / p).read_bytes()) == h, p
    s5.preflight(BASIC)
    assert q.M == (1 << 127) - 1
    assert len(control.DIRECTIVE.encode()) == 20
    data, want = vectors()
    assert len(want.splitlines()) == 37 and want.splitlines().count(ZERO) == 3
    assert q.sha(data.encode()) == "2ce9e9bda19acd79157d6c7550014be482390350ce61bddda1f0f8f2ddeb718c"
    assert q.sha(want.encode()) == "4255c97c8861e204e7d5af0e915fa253545bc2ba855aebb2017547d93404bbb0"
    copies = clones()
    assert [q.blob(x) for x in copies[1:]] == [
        "bde7a9c1a38837d3b279756b68f41346e966299f", "9dc41e9e0bdb6d5c0f7d1b557361073cea9aefce"]
    return copies, data, want


def source(head):
    assert q.git("rev-parse", "HEAD") == head
    assert q.git("rev-list", "--parents", "-n", "1", head).split() == [head, BASE]
    assert q.git("rev-parse", "HEAD:basic") == q.git("rev-parse", BASE + ":basic") == TREE
    assert not q.git("status", "--porcelain", "--untracked-files=no")
    assert set(q.git("diff", "--name-only", BASE, head).splitlines()) == {
        ".github/workflows/canonical-names-lock.yml", "qa/stage5_remainder_vba_pair.py",
        "qa/STAGE5_REMAINDER_VBA_PAIR_CONTRACT_20261212.md"}
    return static()


def consume(args):
    env = os.environ
    assert env["GITHUB_EVENT_NAME"] == "push" and env["GITHUB_REF"] == "refs/heads/BASIC+ਪੰਜਾਬੀ"
    assert env["GITHUB_RUN_ATTEMPT"] == "1" and re.fullmatch("[0-9]+", env["GITHUB_RUN_ID"])
    assert env["GITHUB_SHA"] == args.expected_head and re.fullmatch("[0-9a-f]{40}", args.expected_head)
    auth = {"project_id": "PC-BRANCH-BASIC-PUNJABI", "decision": 11, "scope": SCOPE,
            "head": args.expected_head, "parent": BASE, "run_id": env["GITHUB_RUN_ID"],
            "attempt": 1, "archive_id": 16151886962, "archive_sha256": q.ARCHIVE_SHA}
    raw = args.authorization.read_bytes()
    assert raw == (json.dumps(auth, sort_keys=True) + "\n").encode()
    with args.authorization.with_suffix(".consumed").open("x") as f:
        f.write(q.sha(raw) + "\n")
    (args.output_dir / "authorization.json").write_bytes(raw)


def invoke(provider, proc, out, label, routine, args, limit, deadline):
    receipt = out / (label + ".call.json")
    allowed = min(limit, deadline - time.monotonic())
    assert allowed > 0
    expired = threading.Event()

    def stop():
        expired.set()
        s5.kill_owned_office_group(proc)

    info = dict(status="STARTED", routine=routine, limit_s=limit, allowed_s=allowed,
                input_sha256=q.sha(args[0].encode()) if args else None)
    q.put_json(receipt, info)
    timer = threading.Timer(allowed, stop)
    timer.daemon = True
    start = time.monotonic_ns()
    timer.start()
    try:
        try:
            value = provider.getScript("vnd.sun.star.script:Standard." + routine +
                                       "?language=Basic&location=application").invoke(args, (), ())[0]
        finally:
            timer.cancel()
            timer.join()
        elapsed = (time.monotonic_ns() - start) / 1e9
        assert isinstance(value, str) and len(value) <= 65536
        raw = value.encode("utf-8")
        (out / (label + ".tsv")).write_bytes(raw)
        if expired.is_set() or elapsed > allowed or time.monotonic() > deadline:
            raise TimeoutError(label)
        info.update(status="RETURNED", watchdog=False, elapsed_s=elapsed, output_sha256=q.sha(raw))
        return value, elapsed
    except BaseException as exc:
        info.update(status="ERROR", watchdog=expired.is_set(), elapsed_s=(time.monotonic_ns()-start)/1e9,
                    error=repr(exc))
        raise
    finally:
        q.put_json(receipt, info)


def run_arm(v, out, bigint, payload, expected, raw, want):
    out.mkdir()
    start = time.monotonic()
    deadline = start + 240
    with tempfile.TemporaryDirectory(prefix="pc-basic-vba-pair-") as tmp:
        profile = Path(tmp) / "profile"
        log = out / "office.log"
        proc, ctx = s5.managed_office_session(v.office, profile, log)
        s5.close_managed_office(v.office, proc, ctx)
        target = profile / "user/basic"
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(BASIC, target)
        s5.preflight(target)
        v.inject(target, out)
        (target / "Standard/BigInt.xba").write_bytes(bigint)
        oracle = (target / "Standard/Oracle.xba").read_bytes()
        assert q.blob(oracle) == "ec3bfc07d2a5c2945ac30f88573e520ef06cf288"
        assert (target / "Standard/BigInt.xba").read_bytes() == bigint
        (out / "BigInt.temporary.xba").write_bytes(bigint)
        (out / "Oracle.temporary.xba").write_bytes(oracle)
        copies = {p: q.blob((target / p).read_bytes()) for p in s5.LOCKS}
        assert copies == {**s5.LOCKS, "Standard/BigInt.xba": q.blob(bigint),
                          "Standard/Oracle.xba": q.blob(oracle)}
        q.put_json(out / "profile.json", dict(blobs=copies, reverse_exact=True, mode="0"))
        proc, ctx = s5.managed_office_session(v.office, profile, log)
        tainted = True
        try:
            provider = ctx.ServiceManager.createInstanceWithContext(
                "com.sun.star.script.provider.MasterScriptProviderFactory", ctx).createScriptProvider("")
            def call(label, routine, args, limit):
                return invoke(provider, proc, out, label, routine, args, limit, deadline)

            actual, _ = call("vectors", "BigInt.QAModBatch", (payload,), 45)
            assert actual == expected, "ਬਾਕੀ ਜਾਂ ਗਲਤੀ ਦੇ ਵੇਰਵੇ ਵੱਖਰੇ ਹਨ"
            actual, _ = call("control", "BigInt.QAVBAErrorControlOnly", (), 45)
            assert actual == RAW91, "ਅਸਲੀ ਗਲਤੀ 91 ਸਟੀਕ ਨਹੀਂ"
            progress = out / "visible.rows.txt"
            assert not progress.exists()
            result, duration = call("visible", "Oracle.QARunVisible", (raw, str(progress), "0"), 180)
            assert v.outputs(result) == want and q.sha(result.encode("ascii")) == q.RESULT_SHA
            assert progress.read_text().splitlines() == [str(i) for i in range(1, 47)]
            assert all(q.blob((target / p).read_bytes()) == h for p, h in copies.items())
            tainted = False
        finally:
            s5.close_managed_office(v.office, proc, ctx, tainted=tainted)
    elapsed = time.monotonic() - start
    assert elapsed <= 240
    q.put_json(out / "receipt.json", dict(elapsed_s=elapsed, limit_s=240, watchdog=False,
               vectors=37, zero_divisors=3, control_91=1, visible_rows=46, visible_s=duration))
    return result, duration


def run(a):
    for p in (a.output_dir, a.archive, a.authorization):
        assert ROOT != p and ROOT not in p.parents
    a.output_dir.mkdir(parents=True, exist_ok=False)
    out = a.output_dir
    try:
        q.impose_limits()
        consume(a)
        (original, first, second), data, expected = source(a.expected_head)
        from stage5_cost_profile import frozen, v
        version = subprocess.check_output(["libreoffice", "--version"], timeout=15)
        (out / "libreoffice-version.txt").write_bytes(version)
        assert version.split()[:2] == [b"LibreOffice", b"26.2.7.3"]
        pins = {**PINS, **{p: q.blob((ROOT / p).read_bytes()) for p in
                (".github/workflows/canonical-names-lock.yml", "qa/stage5_remainder_vba_pair.py",
                 "qa/STAGE5_REMAINDER_VBA_PAIR_CONTRACT_20261212.md")}}
        q.put_json(out / "source-locks.json", dict(head=a.expected_head, base=BASE, basic_tree=TREE,
                   pins=pins, cpu=resource.getrlimit(resource.RLIMIT_CPU),
                   address_space=resource.getrlimit(resource.RLIMIT_AS)))
        (out / "BigInt.original.xba").write_bytes(original)
        (out / "Oracle.original.xba").write_bytes((BASIC / "Standard/Oracle.xba").read_bytes())
        (out / "vectors-input.tsv").write_bytes(data.encode())
        (out / "vectors-expected.tsv").write_bytes(expected.encode())
        raw, want = frozen(a.archive, out)
        assert q.sha(raw.encode("ascii")) == q.INPUT_SHA
        assert q.sha((out / "python-expected.tsv").read_bytes()) == q.RESULT_SHA
        left, t1 = run_arm(v, out / "baseline", first, data, expected, raw, want)
        right, t2 = run_arm(v, out / "candidate", second, data, expected, raw, want)
        assert left == right == (out / "python-expected.tsv").read_text()
        for name in ("Oracle.temporary.xba", "vectors.tsv", "control.tsv", "visible.rows.txt"):
            assert (out / "baseline" / name).read_bytes() == (out / "candidate" / name).read_bytes()
        assert source(a.expected_head) == ((original, first, second), data, expected)
        q.put_json(out / "report.json", dict(head=a.expected_head, scope=SCOPE,
                   archive_sha256=q.ARCHIVE_SHA, input_sha256=q.INPUT_SHA, result_sha256=q.RESULT_SHA,
                   all_exact=True, baseline_s=t1, candidate_s=t2, candidate_over_baseline=t2/t1,
                   production_changed=False, stage5_accepted=False))
        (out / "status.txt").write_text("REMAINDER_VBA_PAIR_QA_PASS_NOT_STAGE5_ACCEPTANCE\n")
    except BaseException:
        (out / "error.txt").write_text(traceback.format_exc())
        (out / "status.txt").write_text("REMAINDER_VBA_PAIR_QA_FAILED\n")
        raise
    finally:
        q.manifest(out)


def main():
    if not __debug__:
        raise RuntimeError("ਪੂਰੀ ਜਾਂਚ ਲਾਜ਼ਮੀ ਹੈ")
    if sys.argv[1:] == ["--self-test"]:
        static()
        return
    parser = argparse.ArgumentParser()
    for key in ("output-dir", "archive", "authorization"):
        parser.add_argument("--" + key, type=lambda p: Path(p).resolve(), required=True)
    parser.add_argument("--expected-head", required=True)
    def timeout(signum, frame):
        raise TimeoutError("ਬਾਹਰੀ ਸਮਾਂ ਹੱਦ")
    signal.signal(signal.SIGTERM, timeout)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
