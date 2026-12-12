"""Stage27 üçün sələf, ağac, çağırış və arxiv yoxlamaları."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

BASE = "d0f444c504ed415093d34fee986605da48bb8f7c"
TRANSITION = "b0e78bd81b08293d1e9fb7dde7e98d7dfe54f0de"
RING = "ecb8071ac4603a5a0fe1c216f8a61909f0faaca2"
PREV = "f8d48491d92d8f0fe932eba6b336ce650cd3cf80"
BRANCH = "Rust+Azərbaycan-dili"
REPO = "Sargon17-Green/Pastafarian-Calendar"
PROJECT = "PC-BRANCH-RUST-AZERBAIJANI"
META = "DEVELOPMENT_STAGE.md"
FLOW = ".github/workflows/rust-az-stage27-successor.yml"
CALL = ".github/workflows/rust-az-stage27-inherit.yml"
PLAN = "audit/STAGE_27_PATCH13_PLAN.json"
ADDED = {FLOW, CALL, "qa/stage27_successor.rs", "tools/stage27_successor.py",
         "audit/STAGE_27_PATCH13_SUCCESSOR_2026-12-12.md"}
E = Path("evidence")
M = 2**127 - 1


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def git(*args):
    return subprocess.check_output(["git", *args], timeout=15)


def rev(ref):
    return git("rev-parse", "--verify", ref).decode().strip()


def tree(ref):
    result = {}
    for line in git("ls-tree", "-rz", ref).split(b"\0")[:-1]:
        spec, name = line.decode().split("\t", 1)
        result[name] = spec
    return result


def entry(data):
    raw = b"blob %d\0" % len(data) + data
    return "100644 blob " + hashlib.sha1(raw).hexdigest()


def prior(name):
    return git("cat-file", "blob", BASE + ":" + name)


def workflow_paths(snapshot):
    paths = {}
    for name in snapshot:
        match = re.fullmatch(r"\.github/workflows/rust-az-stage(\d\d)-.+\.yml", name)
        if match:
            number = int(match[1])
        elif name == ".github/workflows/rust-az-reconstructed-discovery08.yml":
            number = 17
        else:
            continue
        if number in range(4, 27) and number != 22:
            need(number not in paths, name)
            paths[number] = name
    need(set(paths) == set(range(4, 27)) - {22}, "sələf siyahısı")
    return paths


def generate(parent, snapshot):
    need(re.fullmatch("[0-9a-f]{40}", parent), "namizəd SHA")
    paths = workflow_paths(snapshot)
    changes = {}
    for number, path in paths.items():
        old = prior(path).decode()
        triggers = old.split("\njobs:\n")[0]
        need((META in triggers) == (number != 21), path)
        if number == 21:
            need(paths[19] in triggers, "Stage19 → Stage21")
        point = re.search(r"^jobs:\n  ([a-zA-Z0-9_-]+):\n", old, re.M)
        need(point and old.count("\njobs:\n") == 1, path)
        prefix = f"""jobs:
  varis27:
    if: github.event_name == 'push' && github.event.before == '{parent}'
    uses: ./{CALL}
    with:
      stage: '{number:02d}'
  {point[1]}:
    if: github.event_name != 'push' || github.event.before != '{parent}'
"""
        changes[path] = (old[:point.start()] + prefix + old[point.end():]).encode()
    old = prior(META).decode()
    for key, value in [
        ("CURRENT_STAGE", "27"), ("CURRENT_KIND", "PATCH13"),
        ("CURRENT_PATCH", "PATCH13"), ("LAST_COMPLETED_STAGE", "27"),
        ("EXPECTED_REPOSITORY_STATE", "PATCH13_STAGE27_ACCEPTED_READY_STAGE28"),
    ]:
        old, count = re.subn("^" + key + "=.*$", key + "=" + value, old, flags=re.M)
        need(count == 1, key)
    need(old.count("# SUCCESSOR_GATE_VALIDATOR_REVISION=12") == 1, META)
    changes[META] = (old.split("# SUCCESSOR_GATE_VALIDATOR_REVISION=")[0] + f"""STAGE27_PATCH13_SCOPE=QA_ONLY_CANONICAL_SHORT_RING
STAGE27_CLOSURE=ACCEPTED
STAGE27_NATIVE_HEAD={RING}
STAGE27_TRANSITION_HEAD={TRANSITION}
STAGE27_SUCCESSOR_HEAD={parent}
STAGE27_LEGACY_AFTER_REJECTION=QA_ONLY
STAGE27_EXACT_UNIFORMITY_CLAIMED=NO
# SUCCESSOR_GATE_VALIDATOR_REVISION=13 (Stage27 qısa halqa QA-sı)
""").encode()
    changes[PLAN] = encode({"project": PROJECT, "candidate": parent, "base": BASE,
                            "sha256": {k: sha(v) for k, v in changes.items()}})
    return changes


def candidate_snapshot(candidate):
    need(rev(BASE + "^{tree}") == "e8f2e40032a61411f5464e6a5387810ce7517c6f", "baza")
    need(rev(BASE + "^") == TRANSITION, "keçid")
    need(git("show", "-s", "--format=%P", candidate).decode().strip() == BASE, "valideyn")
    snapshot, original = tree(candidate), tree(BASE)
    need(set(snapshot) - set(original) == ADDED, "əlavələr")
    need(all(snapshot.get(k) == v for k, v in original.items()), "sələf ağacı")
    need(all(snapshot[k].startswith("100644 blob ") for k in ADDED), "fayl rejimi")
    for k in ("src", "tests", "Cargo.toml", "CANONICAL_NAMES_LOCK.sha256", META):
        need(rev(candidate + ":" + k) == rev(PREV + ":" + k), k)
    need(rev(candidate + ":qa/stage27_canonical_ring") == rev(RING + ":qa/stage27_canonical_ring"), "halqa")
    need(rev(candidate + ":qa/stage26_biased_modulo") == "4e5bab5b4396974995958d61bc53d8b98f9eb336", "RED")
    for target in (PREV, RING, TRANSITION):
        git("merge-base", "--is-ancestor", target, candidate)
    for h, path in (line.split() for line in prior("CANONICAL_NAMES_LOCK.sha256").decode().splitlines()):
        need(sha(prior(path)) == h, path)
    return snapshot


def exact(parent, before, expected, actual):
    need(parent == before, "SHA")
    need(set(expected) == set(actual), "yollar")
    for k, v in expected.items():
        need(v == actual[k], k)


def simulate(candidate, changes):
    # Git ayrıca indeksdə planı qurur. İş qovluğu və budaq dəyişmir.
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(d) / "index"))
        def index(*args, data=None):
            return subprocess.check_output(["git", *args], input=data, env=env, timeout=15)
        index("read-tree", candidate)
        lines = []
        for path, raw in changes.items():
            blob = index("hash-object", "-w", "--stdin", data=raw).strip()
            lines.append(b"100644 " + blob + b"\t" + path.encode() + b"\n")
        index("update-index", "--index-info", data=b"".join(lines))
        return index("write-tree").decode().strip()


def negatives(parent, expected, changes):
    cases = [("SHA", "0" * 40, expected)]
    for label, old, new in [
        ("mərhələ", b"CURRENT_STAGE=27", b"CURRENT_STAGE=28"),
        ("tamamlanma", b"LAST_COMPLETED_STAGE=27", b"LAST_COMPLETED_STAGE=26"),
        ("qəbul", b"STAGE27_CLOSURE=ACCEPTED", b"STAGE27_CLOSURE=NOT_ACCEPTED"),
        ("istehsal", b"PATCH13_IMPLEMENTED=NO", b"PATCH13_IMPLEMENTED=YES"),
        ("geniş yol", b"WIDE_SELECTION_MODIFIED=NO", b"WIDE_SELECTION_MODIFIED=YES"),
    ]:
        cases.append((label, parent, {**expected, META: entry(changes[META].replace(old, new))}))
    for path in ("src/lib.rs", "tests/support/normative_oracle.rs", "qa/stage27_canonical_ring/src/lib.rs",
                 "qa/stage26_biased_modulo/tests/discovery13.rs", PLAN, CALL, FLOW,
                 "qa/stage27_successor.rs", "CANONICAL_NAMES_LOCK.sha256",
                 *workflow_paths(expected).values()):
        need(path in expected, path)
        cases.append((path, parent, {**expected, path: entry(b"x")}))
    cases += [("əlavə", parent, {**expected, "extra": entry(b"x")}),
              ("silinmə", parent, {k: v for k, v in expected.items() if k != META}),
              ("rejim", parent, {**expected, META: expected[META].replace("100644", "100755")})]
    for name, before, actual in cases:
        try:
            exact(parent, before, expected, actual)
        except ValueError:
            continue
        raise ValueError("Nəzarət rədd edilmədi " + name)
    return [x[0] for x in cases]


def api(path, binary=False):
    raw = subprocess.check_output(["gh", "api", f"/repos/{REPO}/{path}"], timeout=45)
    return raw if binary else json.loads(raw)


def archive(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        need(len(names) == len(set(names)) and not z.testzip(), "CRC")
        data = {n: z.read(n) for n in names}
    lines = data.pop("manifest.sha256").decode().splitlines()
    listed = {s[66:].removeprefix("./"): s[:64] for s in lines}
    need(len(lines) == len(listed) and listed == {k: sha(v) for k, v in data.items()}, "manifest")
    return data


def run_info(run, head, job=None):
    r = api(f"actions/runs/{run}")
    need((r["head_sha"], r["head_branch"], r["run_attempt"], r["status"], r["conclusion"]) ==
         (head, BRANCH, 1, "completed", "success"), "icra")
    jobs = api(f"actions/runs/{run}/attempts/1/jobs")["jobs"]
    need(len(jobs) == 1 and jobs[0]["conclusion"] == "success", "iş")
    need(job is None or jobs[0]["id"] == job, "iş nömrəsi")
    return jobs[0]["id"]


def vectors():
    run_info(48977825555, TRANSITION, 150643290685)
    run_info(48977825446, TRANSITION, 150643290145)
    raw = api("actions/artifacts/16617519126/zip", True)
    need(len(raw) == 1415145 and sha(raw) == "3affe888c396803720ebd5c7d29c00f38b7c37669c229ef0b4c0256076eb6195", "keçid ZIP")
    old = archive(raw)
    need(len(old) == 6 and b"SOURCE_AND_PREDECESSOR_LOCKS=PASS" in old["identity.txt"], "kilid")
    previous = archive(old["16581105360.zip"])
    need(previous["strict-red-exit.txt"].strip() == b"101" and
         b"DISCOVERY13_BIASED_MODULO_SELECTION" in previous["strict-red.txt"], "RED101")
    qa = archive(old["16615667578.zip"])
    ins, outs = [], []
    for line, out in zip(qa["input.tsv"].splitlines(), qa["output.tsv"].splitlines(), strict=True):
        i, m, n, x, d = line.split(b"\t")
        if int(m) == M:
            ins.append(b"\t".join([i, n, x, d]))
            outs.append(out)
    for i, n in enumerate((M+1, 2**128-1), 1):
        ins.append(f"W{i}\t{n}\t1\t1".encode())
        outs.append(f"W{i}\tERR".encode())
    for path, rows in [("in.tsv", ins), ("prior.tsv", outs)]:
        (E / path).write_bytes(b"\n".join(rows) + b"\n")


def compare():
    valid = invalid = rejected = changed = huge = 0
    rows = [(E / p).read_text().splitlines() for p in ("in.tsv", "prior.tsv", "out.tsv")]
    for line, old, new in zip(*rows, strict=True):
        i, n, x, d = line.split("\t")
        n, x, d = int(n), int(x), int(d)
        ok = 1 <= n <= M and 1 <= x <= M and d in (-1, 1)
        need(new == old + ("\t1" if ok else "\t0") and old.split("\t")[0] == i, i)
        if not ok:
            need(old == i + "\tERR", i)
            invalid += 1
            continue
        a, k, r = map(int, old.split("\t")[1:])
        limit = M - M % n
        need(1 <= a <= limit and (x - 1 + d*k) % M + 1 == a and r == (a-1) % n + 1, i)
        need(0 <= k <= M-limit and (k == 0) == (x <= limit), i)
        if k:
            need((x-1 + d*(k-1)) % M + 1 > limit, i)
            rejected += 1
        valid += 1
        changed += r != (x-1) % n + 1
        huge += k >= 2**64
    need((valid, invalid, rejected, changed, huge) == (5974, 9, 2028, 1756, 1197), "saylar")
    (E / "calls.json").write_bytes(encode(dict(valid=valid, invalid=invalid, rejected=rejected,
                                                changed=changed, huge=huge)))
    print("STAGE27_LEGACY_CALL_GATE=PASS")


def candidate_proof(candidate, plan):
    runs = api(f"actions/runs?head_sha={candidate}&event=push&per_page=100")["workflow_runs"]
    found = {}
    for path in (FLOW, ".github/workflows/canonical-names-lock.yml"):
        ids = [r["id"] for r in runs if r["path"] == path and r["head_sha"] == candidate]
        need(len(ids) == 1, path)
        found[path] = {"run": ids[0], "job": run_info(ids[0], candidate)}
    run = found[FLOW]["run"]
    arts = api(f"actions/runs/{run}/artifacts")["artifacts"]
    need(len(arts) == 1 and arts[0]["name"] == "rust-az-stage27-varis", "namizəd ZIP")
    a = arts[0]
    raw = api(f"actions/artifacts/{a['id']}/zip", True)
    need(a["size_in_bytes"] == len(raw) and a["digest"] == "sha256:" + sha(raw), "ZIP SHA")
    files = archive(raw)
    report = json.loads(files["report.json"])
    need(files["plan.json"] == plan and report["head"] == candidate, "plan")
    need(report["target"] == rev("HEAD^{tree}"), "sınaq ağacı")
    need(json.loads(files["calls.json"]) == dict(valid=5974, invalid=9, rejected=2028,
                                                changed=1756, huge=1197), "çağırışlar")
    need(files["stderr.txt"] == b"" and files["rustc.txt"].startswith(b"rustc 1.100.1 "), "Rust")
    found[FLOW].update(artifact=a["id"], sha256=sha(raw), size=len(raw))
    (E / "verified.json").write_bytes(encode(found))


def main(mode, stage=None):
    if mode == "compare":
        compare()
        return
    head = rev("HEAD")
    before = os.environ["BEFORE"]
    need(os.environ["GITHUB_SHA"] == head and os.environ["GITHUB_REF_NAME"] == BRANCH, "HEAD")
    need(os.environ["GITHUB_REPOSITORY"] == REPO and os.environ["GITHUB_RUN_ATTEMPT"] == "1", "icra")
    need(git("show", "-s", "--format=%P", head).decode().strip() == before, "tək valideyn")
    first = before == BASE
    candidate = head if first else before
    original = candidate_snapshot(candidate)
    changes = generate(candidate, original)
    expected = {**original, **{path: entry(data) for path, data in changes.items()}}
    if mode == "apply":
        need(first and not git("status", "--porcelain"), "təmiz namizəd")
        need(Path(sys.argv[2]).read_bytes() == changes[PLAN], "təsdiqlənmiş plan")
        for path, data in changes.items():
            Path(path).write_bytes(data)
        return
    need(mode in ("inherit", "proof"), "rejim")
    if mode == "inherit":
        need(not first and stage in {f"{n:02d}" for n in workflow_paths(original)}, "sələf")
    target = simulate(candidate, changes) if first else rev("HEAD^{tree}")
    exact(candidate, head if first else before, expected, tree(target))
    controls = negatives(candidate, expected, changes)
    E.mkdir(exist_ok=True)
    if mode == "proof":
        if first:
            vectors()
            (E / "plan.json").write_bytes(changes[PLAN])
        else:
            candidate_proof(candidate, changes[PLAN])
    report = dict(project=PROJECT, head=head, candidate=candidate, before=before,
                  run=os.environ["GITHUB_RUN_ID"], attempt=1, stage=stage, tree=rev("HEAD^{tree}"),
                  target=target, plan=sha(changes[PLAN]), workflows=22, negative=controls, mode=mode,
                  candidate_only=first, native_rerun=False, production_changed=False)
    (E / "report.json").write_bytes(encode(report))
    print(f"STAGE27_TREE_GATE=PASS HEAD={head} STAGE={stage} NEGATIVE={len(controls)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
