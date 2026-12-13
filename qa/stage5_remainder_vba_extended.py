#!/usr/bin/env python3
"""ਵਿਸਤ੍ਰਿਤ BigInt ਰਿਗ੍ਰੈਸ਼ਨ ਜਾਂਚ; ਸਿਰਫ਼ ਅਲੱਗ QA, Stage5 ਦੀ ਸਵੀਕ੍ਰਿਤੀ ਨਹੀਂ।"""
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

ROOT = Path(__file__).resolve().parents[1]
BASIC = ROOT / "basic"
sys.path.insert(0, str(BASIC / "qa"))

import stage4_bigint_differential as s4
import stage5_calendar_semantic_ci as s5
import stage5_remainder_vba_pair as pair
import stage5_remainder_ab as q

BASE = "d6be32ec7de35b974831f619edcb39403e8af499"
PARENT = "7ed3d16686674e19de49c71d9164e9c6590ac3e8"
TREE = "91423c7aa2fda4be8eb683c990817708f102ba3e"
SCOPE = "DECISION_11_REMAINDER_VBA_EXTENDED_REGRESSION_ONCE"
INPUT_SHA = "d185e1f654611063b405f8c29b2ac6a64b1b1d273e5a39202d8d4dc18167b7f5"
EXPECTED_SHA = "e1b604f86af3eb66c5d950a9c6f5294c2c065e3667aba44510ae50e0bbeb6059"
BASELINE_CLONE = "8945f3c00d9687d8472d23bb62ad576140f58045"
CANDIDATE_CLONE = "ed89311f371059836e3a0e3beb30d5b0a2159e1e"

PINS = {
    **pair.PINS,
    "qa/stage5_remainder_vba_pair.py": "7dd575b766970efb911d0215584ee79c06960e2b",
    "basic/qa/stage4_bigint_differential.py": "5272b76fe4cc673d8cd1952c7de0cbb156ab36a1",
}

PROBE = r'''Public Function QAExtendedBatch(ByVal raw As String) As String
    Dim rows As Variant, i As Long, x As String, result As String
    rows = Split(raw, Chr(10))
    For i = 0 To UBound(rows)
        x = CStr(rows(i))
        result = result & BI_Normalize(x) & Chr(9) & BI_RegularMod(x, BI_M) & Chr(9) & BI_Save(x) & Chr(10)
    Next i
    QAExtendedBatch = result
End Function
'''


def vectors():
    cases, groups = s4.vectors()
    assert len(cases) == len(set(cases)) == 206
    assert len(groups) == 24
    raw = "\n".join(cases)
    rows = []
    for value in cases:
        x = int(value)
        rows.append("\t".join((str(x), str(x % q.M), str(1 + ((x - 1) % q.M)))))
    expected = "\n".join(rows) + "\n"
    assert q.sha(raw.encode("ascii")) == INPUT_SHA
    assert q.sha(expected.encode("ascii")) == EXPECTED_SHA
    return cases, groups, raw, expected


def extended_clones():
    (original, first, second), _, _ = pair.static()
    addition = "\n" + PROBE + "\n"
    a = first.decode("utf-8")
    b = second.decode("utf-8")
    assert a.count(q.MARK) == b.count(q.MARK) == 1
    aa = a.replace(q.MARK, addition + q.MARK, 1)
    bb = b.replace(q.MARK, addition + q.MARK, 1)
    assert aa.replace(addition + q.MARK, q.MARK, 1) == a
    assert bb.replace(addition + q.MARK, q.MARK, 1) == b
    assert [(x, y) for x, y in zip(aa.splitlines(), bb.splitlines()) if x != y] == [
        (q.BEFORE, q.AFTER)
    ]
    assert bb.replace(q.AFTER, q.BEFORE, 1) == aa
    for body in (aa, bb):
        ET.fromstring(body)
    assert aa.count("Option VBASupport 1") == bb.count("Option VBASupport 1") == 1
    assert aa.count("Public Function QAExtendedBatch(") == 1
    assert bb.count("Public Function QAExtendedBatch(") == 1
    assert q.blob(aa.encode("utf-8")) == BASELINE_CLONE
    assert q.blob(bb.encode("utf-8")) == CANDIDATE_CLONE
    return original, aa.encode("utf-8"), bb.encode("utf-8")


def static():
    for path, expected in PINS.items():
        assert q.blob((ROOT / path).read_bytes()) == expected, path
    s5.preflight(BASIC)
    assert q.M == s4.M == (1 << 127) - 1
    copies = extended_clones()
    cases, groups, raw, expected = vectors()
    assert len(expected.splitlines()) == 206
    assert len(set(groups)) == 24
    for center, plus, minus in groups:
        assert {center, plus, minus} <= set(cases)
        assert int(plus) == int(center) + q.M and int(minus) == int(center) - q.M
    assert len(expected.encode("ascii")) <= 65536
    return copies, cases, groups, raw, expected


def source(head):
    assert re.fullmatch("[0-9a-f]{40}", head)
    assert q.git("rev-parse", "HEAD") == head
    assert q.git("rev-list", "--parents", "-n", "1", head).split() == [head, PARENT]
    assert q.git("rev-parse", "HEAD:basic") == q.git("rev-parse", BASE + ":basic") == TREE
    assert not q.git("status", "--porcelain", "--untracked-files=no")
    assert set(q.git("diff", "--name-only", BASE, head).splitlines()) == {
        ".github/workflows/canonical-names-lock.yml",
        "qa/STAGE5_REMAINDER_VBA_EXTENDED_CONTRACT_20261213.md",
        "qa/stage5_remainder_vba_extended.py",
    }
    return static()


def consume(args):
    env = os.environ
    assert env["GITHUB_EVENT_NAME"] == "push"
    assert env["GITHUB_REF"] == "refs/heads/BASIC+ਪੰਜਾਬੀ"
    assert env["GITHUB_RUN_ATTEMPT"] == "1"
    assert re.fullmatch(r"[0-9]+", env["GITHUB_RUN_ID"])
    assert env["GITHUB_SHA"] == args.expected_head
    auth = {
        "project_id": "PC-BRANCH-BASIC-PUNJABI",
        "head": args.expected_head,
        "scope": SCOPE,
        "decision": 11,
        "run_id": env["GITHUB_RUN_ID"],
        "attempt": 1,
        "parent": PARENT,
        "input_sha256": INPUT_SHA,
        "expected_sha256": EXPECTED_SHA,
        "cases": 206,
        "metamorphic_checks": 48,
    }
    raw = args.authorization.read_bytes()
    assert raw == (json.dumps(auth, sort_keys=True) + "\n").encode("utf-8")
    with args.authorization.with_suffix(".consumed").open("x", encoding="ascii") as f:
        f.write(q.sha(raw) + "\n")
    (args.output_dir / "authorization.json").write_bytes(raw)


def invoke(provider, proc, out, payload, expected, deadline):
    receipt = out / "native.call.json"
    allowed = min(180, deadline - time.monotonic())
    assert allowed > 0
    expired = threading.Event()
    info = {
        "status": "STARTED",
        "routine": "BigInt.QAExtendedBatch",
        "limit_s": 180,
        "allowed_s": allowed,
        "input_sha256": q.sha(payload.encode("ascii")),
    }
    q.put_json(receipt, info)

    def stop():
        expired.set()
        s5.kill_owned_office_group(proc)

    timer = threading.Timer(allowed, stop)
    timer.daemon = True
    started = time.monotonic_ns()
    timer.start()
    try:
        try:
            value = provider.getScript(
                "vnd.sun.star.script:Standard.BigInt.QAExtendedBatch?language=Basic&location=application"
            ).invoke((payload,), (), ())[0]
        finally:
            timer.cancel()
            timer.join()
        elapsed = (time.monotonic_ns() - started) / 1e9
        assert isinstance(value, str) and len(value) <= 65536
        raw = value.encode("utf-8")
        (out / "regression.tsv").write_bytes(raw)
        if expired.is_set() or elapsed > allowed or time.monotonic() > deadline:
            raise TimeoutError("QAExtendedBatch")
        assert value == expected, "ਮੂਲ ਕਾਰਜਕਾਰੀ ਨਤੀਜਾ ਸੁਤੰਤਰ Python ਉਮੀਦ ਨਾਲ ਵੱਖਰਾ ਹੈ"
        assert len(value.splitlines()) == 206
        info.update(status="RETURNED", watchdog=False, elapsed_s=elapsed, output_sha256=q.sha(raw))
        return value, elapsed
    except BaseException as exc:
        info.update(
            status="ERROR",
            watchdog=expired.is_set(),
            elapsed_s=(time.monotonic_ns() - started) / 1e9,
            error=repr(exc),
        )
        raise
    finally:
        q.put_json(receipt, info)


def run_arm(out, bigint, payload, expected):
    import stage3_native_ci as office
    out.mkdir()
    started = time.monotonic()
    deadline = started + 240
    with tempfile.TemporaryDirectory(prefix="pc-basic-remainder-extended-") as temp:
        profile = Path(temp) / "profile"
        log = out / "office.log"
        proc, ctx = s5.managed_office_session(office, profile, log)
        s5.close_managed_office(office, proc, ctx)
        target = profile / "user/basic"
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(BASIC, target)
        s5.preflight(target)
        (target / "Standard/BigInt.xba").write_bytes(bigint)
        assert q.blob((target / "Standard/BigInt.xba").read_bytes()) == q.blob(bigint)
        for path, expected_blob in PINS.items():
            if path.startswith("basic/") and path != "basic/Standard/BigInt.xba":
                copied = target / path[len("basic/"):]
                assert q.blob(copied.read_bytes()) == expected_blob, path
        (out / "BigInt.temporary.xba").write_bytes(bigint)
        q.put_json(
            out / "profile.json",
            {
                "bigint_blob": q.blob(bigint),
                "other_basic_source_pins_unchanged": True,
                "temporary_profile_only": True,
            },
        )
        proc, ctx = s5.managed_office_session(office, profile, log)
        tainted = True
        try:
            provider = ctx.ServiceManager.createInstanceWithContext(
                "com.sun.star.script.provider.MasterScriptProviderFactory", ctx
            ).createScriptProvider("")
            value, duration = invoke(provider, proc, out, payload, expected, deadline)
            assert q.blob((target / "Standard/BigInt.xba").read_bytes()) == q.blob(bigint)
            assert all(
                q.blob((target / path[len("basic/"):]).read_bytes()) == expected_blob
                for path, expected_blob in PINS.items()
                if path.startswith("basic/") and path != "basic/Standard/BigInt.xba"
            )
            tainted = False
        finally:
            s5.close_managed_office(office, proc, ctx, tainted=tainted)
    elapsed = time.monotonic() - started
    assert elapsed <= 240
    q.put_json(
        out / "receipt.json",
        {
            "elapsed_s": elapsed,
            "limit_s": 240,
            "watchdog": False,
            "native_invocations": 1,
            "cases": 206,
            "metamorphic_checks": 48,
            "call_s": duration,
        },
    )
    return value, duration


def manifest(out):
    rows = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path != out / "SHA256SUMS":
            rows.append(q.sha(path.read_bytes()) + "  " + path.relative_to(out).as_posix() + "\n")
    (out / "SHA256SUMS").write_text("".join(rows), encoding="ascii")


def run(args):
    for path in (args.output_dir, args.authorization):
        assert path != ROOT and ROOT not in path.parents
    args.output_dir.mkdir(parents=True, exist_ok=False)
    out = args.output_dir
    try:
        q.impose_limits()
        (original, baseline, candidate), cases, groups, payload, expected = source(args.expected_head)
        consume(args)
        version = subprocess.check_output(["libreoffice", "--version"], timeout=15)
        (out / "libreoffice-version.txt").write_bytes(version)
        assert version.split()[:2] == [b"LibreOffice", b"26.2.7.3"]
        pins = {
            **PINS,
            "qa/stage5_remainder_vba_extended.py": q.blob((ROOT / "qa/stage5_remainder_vba_extended.py").read_bytes()),
            "qa/STAGE5_REMAINDER_VBA_EXTENDED_CONTRACT_20261213.md": q.blob(
                (ROOT / "qa/STAGE5_REMAINDER_VBA_EXTENDED_CONTRACT_20261213.md").read_bytes()
            ),
            ".github/workflows/canonical-names-lock.yml": q.blob(
                (ROOT / ".github/workflows/canonical-names-lock.yml").read_bytes()
            ),
        }
        q.put_json(
            out / "source-locks.json",
            {
                "head": args.expected_head,
                "base": BASE,
                "parent": PARENT,
                "basic_tree": TREE,
                "pins": pins,
                "cpu": resource.getrlimit(resource.RLIMIT_CPU),
                "address_space": resource.getrlimit(resource.RLIMIT_AS),
            },
        )
        (out / "BigInt.original.xba").write_bytes(original)
        (out / "BigInt.baseline-clone.xba").write_bytes(baseline)
        (out / "BigInt.candidate-clone.xba").write_bytes(candidate)
        (out / "input.tsv").write_text(payload, encoding="ascii")
        (out / "python-expected.tsv").write_text(expected, encoding="ascii")
        q.put_json(
            out / "clone-pair.json",
            {
                "baseline_blob": q.blob(baseline),
                "candidate_blob": q.blob(candidate),
                "only_call_site_difference": True,
                "option_vbasupport_1_in_both": True,
                "reverse_diff_exact": True,
            },
        )
        left, baseline_s = run_arm(out / "baseline", baseline, payload, expected)
        right, candidate_s = run_arm(out / "candidate", candidate, payload, expected)
        assert left == right == expected
        for result in (left, right):
            by_input = {}
            for value, line in zip(cases, result.splitlines(), strict=True):
                fields = tuple(line.split("\t"))
                assert len(fields) == 3
                by_input[value] = fields
            metamorphic_checks = 0
            for center, plus, minus in groups:
                assert by_input[center][1:] == by_input[plus][1:] == by_input[minus][1:]
                metamorphic_checks += 2
            assert metamorphic_checks == 48
        assert q.sha(left.encode("ascii")) == EXPECTED_SHA
        assert source(args.expected_head) == ((original, baseline, candidate), cases, groups, payload, expected)
        q.put_json(
            out / "report.json",
            {
                "head": args.expected_head,
                "scope": SCOPE,
                "input_sha256": INPUT_SHA,
                "expected_sha256": EXPECTED_SHA,
                "cases_per_arm": 206,
                "metamorphic_checks": 48,
                "native_invocations": 2,
                "all_exact": True,
                "baseline_s": baseline_s,
                "candidate_s": candidate_s,
                "candidate_over_baseline": candidate_s / baseline_s,
                "production_changed": False,
                "stage5_accepted": False,
                "stage4_reopened": False,
                "timing_scope": "ਇੱਕ ਕ੍ਰਮਵਾਰ ਜੋੜਾ। ਨਿਯੰਤਰਿਤ ਬੈਂਚਮਾਰਕ ਨਹੀਂ",
            },
        )
        (out / "status.txt").write_text(
            "REMAINDER_VBA_EXTENDED_QA_PASS_NOT_STAGE5_ACCEPTANCE\n", encoding="ascii"
        )
    except BaseException:
        (out / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        (out / "status.txt").write_text("REMAINDER_VBA_EXTENDED_QA_FAILED\n", encoding="ascii")
        raise
    finally:
        manifest(out)


def main():
    if not __debug__:
        raise RuntimeError("ਸਾਰੀਆਂ ਪੂਰੀਆਂ ਜਾਂਚ-ਸ਼ਰਤਾਂ ਲਾਜ਼ਮੀ ਹਨ")
    if sys.argv[1:] == ["--self-test"]:
        static()
        print("REMAINDER_VBA_EXTENDED_SELFTEST_PASS cases=206 metamorphic=48")
        return
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=lambda p: Path(p).resolve(), required=True)
    parser.add_argument("--authorization", type=lambda p: Path(p).resolve(), required=True)
    parser.add_argument("--expected-head", required=True)
    def timeout(signum, frame):
        raise TimeoutError("ਬਾਹਰੀ ਸਮਾਂ ਸੀਮਾ ਪੂਰੀ ਹੋਈ")
    signal.signal(signal.SIGTERM, timeout)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
