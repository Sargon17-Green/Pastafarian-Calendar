#!/usr/bin/env python3
"""ਜਮੀ ਕਤਾਰ ਤੋਂ 12 ਗੇੜਾਂ ਦੀ ਵੱਖਰੀ ਜਾਂਚ। ਪੁਰਾਣਾ ਗੇਟ ਮੁੜ ਨਹੀਂ ਚੱਲਦਾ।"""
from math import factorial
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from xml.etree import ElementTree

import stage5_remainder_gap_one as gap
import stage5_remainder_vba_pair as pair
import stage5_remainder_gate_reference as ref
import stage5_remainder_ab as q
import stage5_calendar_semantic_ci as s5

BASE = "08ffc016271fdc6e2728d4283d2008ab606b1ae1"
SCOPE = "DECISION_11_FROZEN_STIR12_PAIR_ONCE"
FILES = ("qa/stage5_remainder_stir.py", "qa/stage5_remainder_gate_reference.py",
         "qa/stage5_remainder_gap_one.py", "qa/STAGE5_REMAINDER_STIR_CONTRACT_20261213.md",
         ".github/workflows/canonical-names-lock.yml")
PINS = {**gap.PINS, FILES[2]: "c8614753e648743f59ea9e714cb67dbddfd14fb2"}
INPUT = "6b017d56b345f9015ad778b0d2190e6e2744f6008c0b0f74a62bd0adcc9926b7"
BASIC = pair.BASIC
PROBE = r'''
Public Function QAStirOnly(ByVal raw As String) As String
    Dim fields As Variant, b(1 To 6) As String, ids(1 To 6) As Long
    Dim i As Long, work As Variant, answer As Variant, rankValue As String
    Dim sauce(0 To 1) As Variant
    fields = Split(raw, Chr(9))
    If UBound(fields) <> 11 Then
        QAStirOnly = "E_INPUT"
        Exit Function
    End If
    For i = 1 To 6
        b(i) = CStr(fields(i - 1))
        ids(i) = CLng(fields(i + 5))
    Next i
    QAStirRows = ""
    work = b
    sauce(0) = OraclePostStir12(work)
    sauce(1) = ids
    answer = OracleAskBowl(sauce, 1, SEAL_GATE_GAP)
    rankValue = OracleChooseRank(answer, "922")
    QAStirOnly = QAStirRows & CStr(answer(0)) & Chr(9) & CStr(answer(1)) & Chr(9) & rankValue & Chr(9) & CStr(41 + CLng(rankValue)) & Chr(10)
End Function
'''
TRACE = '''        For id = 1 To 6
            QAStirRows = QAStirRows & CStr(bowls(id)) & Chr(9)
        Next id
        QAStirRows = QAStirRows & Chr(10)
'''


def inject():
    original = (BASIC / "Standard/Oracle.xba").read_bytes()
    text = original.decode()
    anchor = "    Next stir\n    OraclePostStir12 = bowls"
    edits = [("Option Explicit\n", "Option Explicit\nPrivate QAStirRows As String\n"),
             (anchor, TRACE + anchor), (q.MARK, PROBE + q.MARK)]
    for old, new in edits:
        assert text.count(old) == 1 and new not in text
        text = text.replace(old, new, 1)
    restored = text
    for old, new in reversed(edits):
        assert restored.count(new) == 1
        restored = restored.replace(new, old, 1)
    assert restored.encode() == original
    ElementTree.fromstring(text)
    return original, text.encode()


def prediction():
    table = ref.stones()
    counts = [1, 2, 2, 3, 1]
    _, visible = ref.timeline(counts, table)
    history = list(ref.apply_drops(ref.initial_bowls(counts), visible, table))
    rows = [[*b, *(k+1 for k in order)] for b, order in history]
    assert q.sha(ref.encode(rows)) == ref.FROZEN["drops_output"]
    raw = "\t".join(map(str, rows[-1]))
    assert q.sha(raw.encode()) == INPUT
    last, order46 = history[-1]
    b = list(last)
    rounds = []
    for i in range(1, 13):
        saved = (sum(b) + 149*i) % q.M or q.M
        rank = (saved-1) % 720
        pool, perm = list(range(6)), []
        for j in range(5, -1, -1):
            digit, rank = divmod(rank, factorial(j))
            perm.append(pool.pop(digit))
        old = b.copy()
        for pos, j in enumerate(perm, 1):
            left, right = old[perm[pos-2]], old[perm[pos % 6]]
            t = old[j] + 3*left + 5*right + saved + i + pos**2
            b[j] = (t*t + 7*left*right) % q.M or q.M
        rounds.append(b.copy())
    assert b == ref.stir(last)
    neighbor = order46[(order46.index(0) + 1) % 6]
    first = ((b[0] + 182)**2 + 179*b[neighbor] + 1) % q.M or q.M
    direction_number = ((first + 195)**2 + 193*first + 197*b[5]) % q.M or q.M
    assert first <= q.M - q.M % 922
    tail = [first, 2*(direction_number % 2)-1, (first-1) % 922 + 1, (first-1) % 922 + 42]
    assert tail == [127424040794678310735781784602531268870, -1, 462, 503]
    return raw, ref.encode(rounds).decode() + "\t".join(map(str, tail)) + "\n"


def static():
    for name, digest in PINS.items():
        assert q.blob((q.ROOT / name).read_bytes()) == digest, name
    clones, _, _ = pair.static()
    return clones, inject(), prediction()


def check_source():
    head = os.environ["GITHUB_SHA"]
    assert q.git("rev-list", "--parents", "-n", "1", "HEAD").split() == [head, BASE]
    assert q.git("rev-parse", "HEAD:basic") == q.git("rev-parse", BASE+":basic") == pair.TREE
    assert set(q.git("diff", "--name-only", BASE, head).splitlines()) == set(FILES)
    assert not q.git("status", "--porcelain", "--untracked-files=no")
    assert q.git("show", BASE+":"+FILES[1]) + "\n" == (q.ROOT / FILES[1]).read_text().replace(
        "save(x*x + 7*l*r)", "save(x*x + 7*l*r + i)", 1)
    return {**PINS, **{p: q.blob((q.ROOT / p).read_bytes()) for p in FILES}}


def arm(out, bigint, oracle, raw):
    import stage3_native_ci as office
    start = time.monotonic()
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="basic-stir12-") as tmp:
        profile = Path(tmp) / "profile"
        log = out / "office.log"
        proc, ctx = s5.managed_office_session(office, profile, log)
        s5.close_managed_office(office, proc, ctx)
        target = profile / "user/basic"
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(BASIC, target)
        s5.preflight(target)
        wanted = {k[6:]: v for k, v in PINS.items() if k.startswith("basic/")}
        for module, data in (("BigInt.xba", bigint), ("Oracle.xba", oracle)):
            name = "Standard/" + module
            (target / name).write_bytes(data)
            (out / module).write_bytes((target / name).read_bytes())
            wanted[name] = q.blob(data)

        def verify(name):
            actual = {k: q.blob((target/k).read_bytes()) for k in wanted}
            q.put_json(out / name, actual)
            assert actual == wanted

        verify("before.json")
        proc, ctx = s5.managed_office_session(office, profile, log)
        tainted = True
        try:
            provider = ctx.ServiceManager.createInstanceWithContext(
                "com.sun.star.script.provider.MasterScriptProviderFactory", ctx).createScriptProvider("")
            value, elapsed = pair.invoke(provider, proc, out, "stir", "Oracle.QAStirOnly",
                                         (raw,), 45, start+240)
            verify("after.json")
            tainted = False
        finally:
            s5.close_managed_office(office, proc, ctx, tainted=tainted)
    total = time.monotonic()-start
    assert total <= 240
    q.put_json(out / "receipt.json", dict(profile_s=total, call_s=elapsed, invocations=1))
    return value


def run():
    env = os.environ
    out = Path(env["RUNNER_TEMP"]).resolve() / "stir-evidence/result"
    assert q.ROOT not in out.parents
    out.mkdir(parents=True, exist_ok=False)
    try:
        q.impose_limits()
        pins = check_source()
        (original, a, b), (oracle, traced), (raw, expected) = static()
        version = subprocess.check_output(["libreoffice", "--version"], timeout=15)
        (out / "version.txt").write_bytes(version)
        assert version.split()[:2] == [b"LibreOffice", b"26.2.7.3"]
        assert env["GITHUB_EVENT_NAME"] == "push" and env["GITHUB_RUN_ATTEMPT"] == "1"
        assert env["GITHUB_REF"] == "refs/heads/BASIC+ਪੰਜਾਬੀ" and env["GITHUB_RUN_ID"].isdigit()
        assert env["GITHUB_REPOSITORY"] == "Sargon17-Green/Pastafarian-Calendar"
        q.put_json(out / "source-locks.json", dict(pins=pins, basic_tree=pair.TREE,
                   cpu=resource.getrlimit(resource.RLIMIT_CPU),
                   address_space=resource.getrlimit(resource.RLIMIT_AS)))
        (out / "BigInt.original.xba").write_bytes(original)
        (out / "Oracle.original.xba").write_bytes(oracle)
        (out / "input.tsv").write_bytes(raw.encode())
        (out / "expected.tsv").write_bytes(expected.encode())
        q.put_json(out / "authorization.json", dict(project_id="PC-BRANCH-BASIC-PUNJABI",
                   head=env["GITHUB_SHA"], parent=BASE, scope=SCOPE, attempt=1,
                   run_id=env["GITHUB_RUN_ID"], decision=11, input_sha256=INPUT,
                   expected_sha256=q.sha(expected.encode()), max_invocations=2))
        with (out / "authorization-consumed.txt").open("x", encoding="ascii") as f:
            f.write(q.sha((out / "authorization.json").read_bytes()) + "\n")
        for side, bigint in (("baseline", a), ("candidate", b)):
            value = arm(out / side, bigint, traced, raw)
            assert value == expected, side
        assert pins == check_source()
        q.put_json(out / "report.json", dict(scope=SCOPE, rounds=12, bowls_per_side=72,
                   tail_fields=4, native_invocations=2, historical_run_49104268912="failure",
                   stage5_accepted=False, production_changed=False))
        (out / "status.txt").write_text("STIR12_QA_PASS_NOT_STAGE5_ACCEPTANCE\n", encoding="ascii")
    except BaseException:
        (out / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        (out / "status.txt").write_text("STIR12_QA_FAILED\n", encoding="ascii")
        raise
    finally:
        sums = [q.sha(p.read_bytes()) + "  " + p.relative_to(out).as_posix() + "\n"
                for p in sorted(out.rglob("*")) if p.is_file()]
        (out / "SHA256SUMS").write_text("".join(sums), encoding="ascii")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("ਸਾਰੀਆਂ ਜਾਂਚਾਂ ਲਾਜ਼ਮੀ ਹਨ")
    if sys.argv[1:] == ["--self-test"]:
        _, (_, traced), (_, expected) = static()
        print(q.blob(traced), q.sha(expected.encode()))
    elif sys.argv[1:] == ["--once"]:
        run()
    else:
        raise SystemExit(2)
