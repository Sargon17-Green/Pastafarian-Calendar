"""DISCOVERY15 şahidini təkrar icra etmədən qəbul ağacını yoxla."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stage27_successor as p
import stage29_acceptance as prev

PREV = "60adef53cea665f694c4728f417e12605daf43bf"
PREV_TREE = "3c192f05e21f5ff9d35f6f9b3a4d9ffdd50795e2"
PARENT = "b50510b89b7bab64d4fef054ed2c99bb62c0deb7"
NATIVE = "a62a2c117778d54f153013faa4da132cb1ceb847"
NATIVE_TREE = "0de77b2241adda5305d583d4afe19f4fd6d89924"
BASE = "8e2dca60ace2a9aec53d1c3d7eaf1dce7456b105"
BASE_TREE = "21d7f1fc68a679ea1319e2aaedeb0f476a076a6a"
ZIP_SHA = "30b11f0840a1cdc4f84b80c4e528b544e0d10b4454bd449f71c3fa881b28c48a"
FLOW = ".github/workflows/rust-az-stage30-acceptance.yml"
CALL = ".github/workflows/rust-az-stage30-inherit.yml"
PLAN = "audit/STAGE_30_DISCOVERY15_ACCEPTANCE_PLAN.json"
NEW = {FLOW, CALL, "tools/stage30_acceptance.py",
       "audit/STAGE_30_DISCOVERY15_ACCEPTANCE_CONTRACT_2026-12-13.md"}
ART = "rust-az-stage30-qebul"
RUN = 49099589646


def prior(ref, path):
    return p.git("show", ref + ":" + path)


def ancestry():
    for ref, parent, tree, count in (
        (PARENT, PREV, "2b411a7bf7a4688a3d8bd1609f6fbba4b48b2c49", 1),
        (NATIVE, PARENT, NATIVE_TREE, 6), (BASE, NATIVE, BASE_TREE, 1)
    ):
        p.need(p.git("show", "-s", "--format=%P", ref).decode().strip() == parent and
               p.rev(ref + "^{tree}") == tree, "valideyn və ağac")
        diff = p.git("diff", "--name-status", parent, ref).splitlines()
        p.need(len(diff) == count and all(x.startswith(b"A\t") for x in diff), "əlavələr")
    p.need(p.rev(PREV + "^{tree}") == PREV_TREE, "Stage29 ağacı")
    p.need(p.rev(BASE + ":src/lib.rs") == "062c31d94e12d71a29fe993f3c66f9d09a0325b7" and
           p.rev(BASE + ":tests/support/normative_oracle.rs") ==
           "8881f34deadecf43a2c897088b791f4892a160db", "mənbə kilidləri")


def native(files):
    p.need(set(files) == set("Cargo.lock fetch.txt format.txt head.txt normal.exit normal.txt "
                             "oracle.txt run.txt strict.exit strict.txt toolchain.txt".split()), "ZIP")
    p.need(files["head.txt"].decode().splitlines() == [NATIVE, PARENT, NATIVE_TREE] and
           files["run.txt"].decode().splitlines() == [str(RUN), "1"], "icra kimliyi")
    p.need(files["Cargo.lock"] == prior(NATIVE, "qa/stage30_gate/Cargo.lock") and
           not files["format.txt"] and files["toolchain.txt"].startswith(b"rustc 1.100.1 ") and
           b"\ncargo 1.100.1 " in files["toolchain.txt"], "Rust kilidi")
    normal, strict = files["normal.txt"].decode(), files["strict.txt"].decode()
    p.need(files["normal.exit"] == b"0\n" and normal.count("test result:") == 1 and
           "test result: ok. 1 passed; 0 failed; 1 ignored;" in normal, "əsas sınaq")
    days = [s * n for n in (1, 2, 3, 922, 2**64, 2**127, 2**256) for s in (1, -1)]
    rows = [x.split("\t") for x in normal.splitlines() if "DISCOVERY15_ROW" in x]
    p.need(len(rows) == len(days), "şahid sayı")
    for i, (row, step) in enumerate(zip(rows, days, strict=True), 1):
        tag, rid, signed, base, actual, expected = row
        p.need(tag == "DISCOVERY15_ROW" and (int(rid), int(signed), int(base)) ==
               (i, step, -15055671), "şahidin girişi")
        p.need(int(expected) - int(base) == step and int(actual) - int(expected) ==
               (0 if step > 0 else -2 * step), "şahidin fərqi")
    p.need(files["strict.exit"] == b"101\n" and strict.count("panicked at") == 1 and
           "thread 'tests::strict_negative_gate_question'" in strict and
           strict.count("DISCOVERY15_NEGATIVE_GATE_QUESTION") == 1 and
           "DISCOVERY15_NEGATIVE_GATE_QUESTION\n  left: -15055670\n right: -15055672\n" in strict and
           "test result: FAILED. 0 passed; 1 failed; 0 ignored;" in strict, "RED101")
    p.need(files["oracle.txt"].strip() ==
           b"DISCOVERY15_ORACLE=PASS ROWS=14 POSITIVE=7 NEGATIVE_DIVERGENCE=7 STRICT_RED=101", "istinad")
    return len(rows)


def successful(head):
    page = p.api(f"actions/runs?head_sha={head}&event=push&per_page=100")
    runs = page["workflow_runs"]
    p.need(page["total_count"] == len(runs) and all(
        (r["head_sha"], r["head_branch"], r["run_attempt"], r["status"], r["conclusion"]) ==
        (head, p.BRANCH, 1, "completed", "success") for r in runs), "canlı icralar")
    return runs


def evidence():
    audit = prior(PARENT, "audit/STAGE_29_PATCH14_ACCEPTANCE_2026-12-13.md").decode()
    table = re.findall(r"^\| (\d\d) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| ([0-9a-f]{64}) \|$", audit, re.M)
    p.need("STAGE29_CLOSURE=ACCEPTED" in audit and len(table) == 24, "sələf auditi")
    controls = successful(PREV)
    p.need(len(controls) == 25 and {r["id"] for r in controls} ==
           {49098900956, *(int(row[1]) for row in table)}, "25 sələf qapısı")
    for run, head, job in [(49098900956, PREV, 151032249744), (49098900986, PREV, 151032249966),
                           (RUN, NATIVE, 151034409420), (49099589599, NATIVE, 151034409445),
                           (49099740266, BASE, 151034881492)]:
        p.run_info(run, head, job)
    old = prev.get_zip(49098900986, 16669074091, 1384,
                       "f92e65b125bc33885f9a2be2a3770a603c5daa381a2d02674240017a52d33841",
                       "rust-az-stage29-qebul")
    report = json.loads(old["report.json"])
    p.need(report["head"] == PREV and report["target"] == report["tree"] == PREV_TREE and
           report["plan"] == p.sha(prior(PREV, prev.PLAN)) and len(report["negative"]) == 53 and
           report["candidate_only"] is False and report["production_changed"] is False, "Stage29 sübutu")
    files = prev.get_zip(RUN, 16670580928, 3969, ZIP_SHA, "rust-az-stage30-gate")
    rows = native(files)
    for key, value in (("strict.exit", b"0\n"), ("normal.exit", b"101\n"),
                       ("normal.txt", files["normal.txt"].replace(b"-15055670", b"-15055672")),
                       ("strict.txt", files["strict.txt"].replace(b"-15055672", b"-15055670")),
                       ("run.txt", b"0\n1\n"), ("oracle.txt", b"")):
        try:
            native({**files, key: value})
        except ValueError:
            continue
        raise ValueError("saxta sübut keçdi " + key)
    return dict(stage29_runs=25, stage29_negative=53, strict_red=101, native_rows=rows,
                native_run=RUN, native_head=NATIVE, artifact=16670580928, sha256=ZIP_SHA,
                crc=12, manifest=11, tamper_rejected=6, production_changed=False, native_rerun=False)


def paths(snap):
    return {**p.workflow_paths(snap), 28: prev.d.FLOW, 29: prev.FLOW}


def make_plan(candidate, snap):
    changes = {}
    guard = "github.event.before != '1237f7459dc6fb25cdc84c6cd297c35eb6c59650'"
    for n, path in paths(snap).items():
        text = prior(BASE, path).decode()
        job = (f"  varis30:\n    if: github.event_name == 'push' && github.event.before == '{candidate}'\n"
               f"    uses: ./{CALL}\n    with:\n      stage: '{n:02d}'\n")
        if n == 29:
            point = "jobs:\n  qebul:\n"
            p.need(text.count(point) == 1, path)
            text = text.replace(point, "jobs:\n" + job + "  qebul:\n" +
                                f"    if: github.event.before != '{candidate}'\n")
        else:
            point = "jobs:\n  varis29:\n"
            p.need(text.count(point) == text.count(guard) == 1, path)
            text = text.replace(point, "jobs:\n" + job + "  varis29:\n")
            text = text.replace(guard, guard + f" && github.event.before != '{candidate}'")
        changes[path] = text.encode()
    meta = prior(BASE, p.META).decode()
    for old, new in [
        ("CURRENT_STAGE=29", "CURRENT_STAGE=30"),
        ("CURRENT_KIND=PATCH14", "CURRENT_KIND=DISCOVERY15"),
        ("LAST_COMPLETED_STAGE=29", "LAST_COMPLETED_STAGE=30"),
        ("PATCH14_STAGE29_ACCEPTED_READY_STAGE30", "DISCOVERY15_STAGE30_ACCEPTED_READY_STAGE31"),
    ]:
        p.need(meta.count(old) == 1, old)
        meta = meta.replace(old, new)
    p.need(meta.count("# SUCCESSOR_GATE_VALIDATOR_REVISION=15") == 1, p.META)
    changes[p.META] = (meta.split("# SUCCESSOR_GATE_VALIDATOR_REVISION=")[0] +
        f"STAGE30_DISCOVERY15_SCOPE=RECONSTRUCTED_QA_ONLY\nSTAGE30_NATIVE_HEAD={NATIVE}\n"
        "STAGE30_STRICT_RED=CONFIRMED_EXIT101\nSTAGE30_CLOSURE=ACCEPTED\nPATCH15_IMPLEMENTED=NO\n"
        "# SUCCESSOR_GATE_VALIDATOR_REVISION=16 (Stage30 sual günü)\n").encode()
    changes[PLAN] = p.encode(dict(project=p.PROJECT, base=BASE, candidate=candidate,
                                  native=NATIVE, sha256={k: p.sha(v) for k, v in changes.items()}))
    return changes


def negative(candidate, expected, changes):
    cases = []
    def reject(name, test, before=candidate):
        try:
            p.exact(candidate, before, expected, test)
        except ValueError:
            cases.append(name)
            return
        raise ValueError("mənfi nəzarət " + name)
    reject("SHA", expected, "0" * 40)
    reject("əlavə", {**expected, "x": p.entry(b"x")})
    reject("silinmə", {k: v for k, v in expected.items() if k != FLOW})
    reject("rejim", {**expected, p.META: expected[p.META].replace("100644", "100755")})
    for key in ("CURRENT_STAGE=30", "LAST_COMPLETED_STAGE=30", "CURRENT_PATCH=PATCH14",
                "STAGE29_CLOSURE=ACCEPTED", "STAGE30_CLOSURE=ACCEPTED", "PATCH15_IMPLEMENTED=NO",
                "STAGE30_STRICT_RED=CONFIRMED_EXIT101", "WIDE_SELECTION_MODIFIED=NO",
                "PRODUCTION_ENTRYPOINT=UNCHANGED", "STAGE29_PRODUCTION_PATCH14_IMPLEMENTED=NO"):
        data = changes[p.META]
        p.need(key.encode() in data, key)
        reject(key, {**expected, p.META: p.entry(data.replace(key.encode(), b"x"))})
    for path in sorted(expected):
        reject(path, {**expected, path: p.entry("dəyişdirildi".encode())})
    return cases


def candidate_proof(candidate, target, plan, checks):
    runs = successful(candidate)
    p.need(len(runs) == 2 and {r["path"] for r in runs} == {FLOW, prev.NAMES}, "iki namizəd işi")
    found = {r["path"]: dict(run=r["id"], job=p.run_info(r["id"], candidate)) for r in runs}
    run = found[FLOW]["run"]
    arts = p.api(f"actions/runs/{run}/artifacts")["artifacts"]
    p.need(len(arts) == 1 and arts[0]["name"] == ART and not arts[0]["expired"], "plan arxivi")
    a = arts[0]
    raw = p.api(f"actions/artifacts/{a['id']}/zip", True)
    p.need(len(raw) == a["size_in_bytes"] and a["digest"] == "sha256:" + p.sha(raw), "plan ZIP")
    files = p.archive(raw)
    report = json.loads(files["report.json"])
    p.need(set(files) == {"report.json", "plan.json"} and files["plan.json"] == plan and
           report["head"] == report["candidate"] == candidate and report["before"] == BASE and
           report["target"] == target and report["tree"] == p.rev(candidate + "^{tree}") and
           report["candidate_only"] is True and report["plan"] == p.sha(plan) and
           report["run"] == str(run) and report["attempt"] == 1 and report["negative"] == checks and
           report["evidence"]["sha256"] == ZIP_SHA and report["evidence"]["native_rows"] == 14 and
           report["evidence"]["tamper_rejected"] == 6 and report["evidence"]["strict_red"] == 101 and
           report["evidence"]["stage29_runs"] == 25, "namizəd sübutu")
    found[FLOW].update(artifact=a["id"], sha256=p.sha(raw), size=len(raw))
    return found


def verify(candidate):
    ancestry()
    p.need(p.git("show", "-s", "--format=%P", candidate).decode().strip() == BASE, "əsas")
    snap, original = p.tree(candidate), p.tree(BASE)
    p.need(set(snap) - set(original) == NEW and all(snap.get(k) == v for k, v in original.items()) and
           all(snap[k].startswith("100644 blob ") for k in NEW), "namizəd ağacı")
    changes = make_plan(candidate, snap)
    target = p.simulate(candidate, changes)
    expected = {**snap, **{k: p.entry(v) for k, v in changes.items()}}
    p.exact(candidate, candidate, expected, p.tree(target))
    return changes, target, negative(candidate, expected, changes)


def main(mode, stage=None):
    head, before = p.rev("HEAD"), os.environ["BEFORE"]
    p.need(os.environ["GITHUB_SHA"] == head and os.environ["GITHUB_REF_NAME"] == p.BRANCH and
           os.environ["GITHUB_REPOSITORY"] == p.REPO and os.environ["GITHUB_RUN_ATTEMPT"] == "1", "HEAD")
    p.need(p.git("show", "-s", "--format=%P", head).decode().strip() == before, "valideyn")
    first = before == BASE
    candidate = head if first else before
    changes, target, controls = verify(candidate)
    tree = p.rev("HEAD^{tree}")
    p.need(first or tree == target, "qəbul ağacı")
    result = dict(project=p.PROJECT, head=head, before=before, candidate=candidate, target=target,
                  tree=tree, run=os.environ["GITHUB_RUN_ID"], attempt=1, stage=stage, mode=mode,
                  candidate_only=first, negative=controls, plan=p.sha(changes[PLAN]),
                  production_changed=False, native_rerun=False)
    p.E.mkdir(exist_ok=True)
    if mode == "inherit":
        p.need(not first and stage in {f"{n:02d}" for n in paths(p.tree(candidate))}, "sələf")
    else:
        p.need(mode == "proof" and stage is None, "rejim")
        if first:
            result["evidence"] = evidence()
            (p.E/"plan.json").write_bytes(changes[PLAN])
        else:
            result["verified"] = candidate_proof(candidate, target, changes[PLAN], controls)
    (p.E/"report.json").write_bytes(p.encode(result))
    print(f"STAGE30_TREE_GATE=PASS HEAD={head} STAGE={stage} NEGATIVE={len(controls)} CANDIDATE_ONLY={first}")


if __name__ == "__main__":
    main(*sys.argv[1:])
