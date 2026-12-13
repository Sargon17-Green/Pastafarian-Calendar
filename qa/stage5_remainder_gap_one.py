#!/usr/bin/env python3
"""ਇੱਕ ਨਵੇਂ ਅਸਥਾਈ ਪ੍ਰੋਫ਼ਾਈਲ ਵਿੱਚ ਪਹਿਲਾ ਰਿਣਾਤਮਕ ਅੰਤਰ।"""
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback

import stage5_remainder_ab as q
import stage5_remainder_vba_pair as pair
import stage5_remainder_gate_reference as ref
import stage5_calendar_semantic_ci as s5

BASE = "7f0aeceace95a2ff215f2b1e91f31a479481d301"
SCOPE = "DECISION_11_REMAINDER_COLD_GAP_MINUS_ONE_ONCE"
CLONE = "9dc41e9e0bdb6d5c0f7d1b557361073cea9aefce"
JOB_FILES = (
    "qa/stage5_remainder_gap_one.py",
    "qa/stage5_remainder_gate_reference.py",
    "qa/STAGE5_REMAINDER_GAP_ONE_CONTRACT_20261213.md",
    ".github/workflows/canonical-names-lock.yml",
)
PINS = {
    **pair.PINS,
    "qa/stage5_remainder_vba_pair.py": "7dd575b766970efb911d0215584ee79c06960e2b",
    "qa/stage5_remainder_gate_reference.py": "37cd1122956368bbb3b308b5a6587bf97bbc6645",
}


def prepare():
    for name, digest in PINS.items():
        assert q.blob((q.ROOT / name).read_bytes()) == digest, name
    (original, baseline, candidate), _, _ = pair.static()
    assert q.blob(candidate) == CLONE
    assert candidate.replace(q.AFTER.encode(), q.BEFORE.encode(), 1) == baseline
    assert ref.M == q.M and ref.F == -15055671
    # ਚਲਾਣ 49104268912 ਦੀ ਪਹਿਲਾਂ ਤੈਅ ਉਮੀਦ 867 ਸੀ। ਉਹ ਅਸਫਲਤਾ ਕਾਇਮ ਹੈ।
    prediction = ref.reference(1, ref.stones())
    assert prediction == dict(step=-1, first=127424040794678310735781784602531268870,
                              direction=-1, rejected=0, rank=462, gap=503)
    return original, candidate, prediction


def source():
    head = os.environ["GITHUB_SHA"]
    assert q.git("rev-list", "--parents", "-n", "1", "HEAD").split() == [head, BASE]
    assert q.git("rev-parse", "HEAD:basic") == q.git("rev-parse", BASE+":basic") == pair.TREE
    assert set(q.git("diff", "--name-only", BASE, head).splitlines()) == set(JOB_FILES)
    assert not q.git("status", "--porcelain", "--untracked-files=no")
    return {**PINS, **{name: q.blob((q.ROOT / name).read_bytes()) for name in JOB_FILES}}


def authorize(out):
    env = os.environ
    assert env["GITHUB_EVENT_NAME"] == "push" and env["GITHUB_RUN_ATTEMPT"] == "1"
    assert env["GITHUB_REF"] == "refs/heads/BASIC+ਪੰਜਾਬੀ"
    assert env["GITHUB_REPOSITORY"] == "Sargon17-Green/Pastafarian-Calendar"
    assert env["GITHUB_RUN_ID"].isdigit()
    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    assert event["before"] == BASE and event["after"] == env["GITHUB_SHA"]
    auth = dict(project_id="PC-BRANCH-BASIC-PUNJABI", scope=SCOPE, decision=11,
                head=env["GITHUB_SHA"], parent=BASE, run_id=env["GITHUB_RUN_ID"],
                attempt=1, clone=CLONE, step="-1", invocations=1)
    q.put_json(out / "authorization.json", auth)
    with (out / "authorization-consumed.txt").open("x", encoding="ascii") as f:
        f.write(q.sha((out / "authorization.json").read_bytes()) + "\n")


def invoke(ctx, proc, out, deadline, expected):
    provider = ctx.ServiceManager.createInstanceWithContext(
        "com.sun.star.script.provider.MasterScriptProviderFactory", ctx).createScriptProvider("")
    script = provider.getScript(
        "vnd.sun.star.script:Standard.Oracle.OracleOneGateGap?language=Basic&location=application")
    expired = threading.Event()

    def stop():
        expired.set()
        s5.kill_owned_office_group(proc)

    allowed = min(180, deadline - time.monotonic())
    assert allowed > 0
    info = dict(status="STARTED", routine="Oracle.OracleOneGateGap", argument="-1",
                limit_s=180, allowed_s=allowed, expected=expected)
    path = out / "call.json"
    q.put_json(path, info)
    timer = threading.Timer(allowed, stop)
    timer.daemon = True
    start = time.monotonic_ns()
    timer.start()
    try:
        try:
            value = script.invoke(("-1",), (), ())[0]
        finally:
            timer.cancel()
            timer.join()
        elapsed = (time.monotonic_ns() - start) / 1e9
        info.update(raw=repr(value), result_type=type(value).__name__, elapsed_s=elapsed)
        if expired.is_set() or elapsed > allowed or time.monotonic() > deadline:
            raise TimeoutError("OracleOneGateGap")
        assert type(value) is int and value == expected and 42 <= value <= 963
        info.update(status="RETURNED", actual=value)
    except BaseException as exc:
        info.update(status="ERROR", error=repr(exc))
        info.setdefault("elapsed_s", (time.monotonic_ns() - start) / 1e9)
        raise
    finally:
        info["watchdog"] = expired.is_set()
        q.put_json(path, info)
    return info


def measure(out, candidate, expected):
    import stage3_native_ci as office
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="basic-gap-one-") as temp:
        profile = Path(temp) / "profile"
        proc, ctx = s5.managed_office_session(office, profile, out / "office.log")
        s5.close_managed_office(office, proc, ctx)
        target = profile / "user/basic"
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(pair.BASIC, target)
        s5.preflight(target)
        (target / "Standard/BigInt.xba").write_bytes(candidate)
        wanted = {p[6:]: h for p, h in PINS.items() if p.startswith("basic/")}
        wanted["Standard/BigInt.xba"] = CLONE

        def inspect():
            actual = {p: q.blob((target / p).read_bytes()) for p in wanted}
            assert actual == wanted
            return actual

        q.put_json(out / "profile-before.json", inspect())
        (out / "BigInt.temporary.xba").write_bytes((target / "Standard/BigInt.xba").read_bytes())
        proc, ctx = s5.managed_office_session(office, profile, out / "office.log")
        tainted = True
        try:
            call = invoke(ctx, proc, out, start + 240, expected)
            q.put_json(out / "profile-after.json", inspect())
            tainted = False
        finally:
            s5.close_managed_office(office, proc, ctx, tainted=tainted)
    duration = time.monotonic() - start
    assert duration <= 240
    return dict(native_invocations=1, actual=call["actual"], call_s=call["elapsed_s"],
                profile_s=duration, profile_limit_s=240, stage5_accepted=False,
                production_changed=False, scope=SCOPE)


def run():
    out = Path(os.environ["RUNNER_TEMP"]).resolve() / "gap-one-evidence/result"
    assert q.ROOT not in out.parents
    out.mkdir(parents=True, exist_ok=False)
    try:
        q.impose_limits()
        pins = source()
        original, candidate, prediction = prepare()
        ver = subprocess.check_output(["libreoffice", "--version"], timeout=15)
        (out / "version.txt").write_bytes(ver)
        assert ver.split()[:2] == [b"LibreOffice", b"26.2.7.3"]
        q.put_json(out / "source-locks.json", dict(pins=pins, basic_tree=pair.TREE,
                   cpu=resource.getrlimit(resource.RLIMIT_CPU),
                   address_space=resource.getrlimit(resource.RLIMIT_AS)))
        (out / "BigInt.original.xba").write_bytes(original)
        q.put_json(out / "prediction.json", prediction)
        authorize(out)
        result = measure(out, candidate, prediction["gap"])
        assert source() == pins and prepare() == (original, candidate, prediction)
        q.put_json(out / "report.json", result)
        (out / "status.txt").write_text("GAP_ONE_QA_PASS_NOT_STAGE5_ACCEPTANCE\n", encoding="ascii")
    except BaseException:
        (out / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        (out / "status.txt").write_text("GAP_ONE_QA_FAILED\n", encoding="ascii")
        raise
    finally:
        sums = [q.sha(p.read_bytes()) + "  " + p.name + "\n" for p in sorted(out.iterdir()) if p.is_file()]
        (out / "SHA256SUMS").write_text("".join(sums), encoding="ascii")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("ਪੂਰੀ ਜਾਂਚ ਲਾਜ਼ਮੀ ਹੈ")
    if sys.argv[1:] == ["--self-test"]:
        print(json.dumps(prepare()[2], sort_keys=True))
    elif sys.argv[1:] == ["--once"]:
        run()
    else:
        raise SystemExit(2)
