"""DISCOVERY14 sınağında giriş sahəsi, müstəqil müqayisə və sələf kilidləri."""
import itertools
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stage27_successor as prev
from stage27_successor import E, M, META, api, archive, encode, entry, exact, git, need, rev, sha, tree

BASE = "99bfcbd0eb673b7d585dba0596ee04f1639c203f"
ACCEPTED = "774e24656de2c96b6b2ceead346f8b0fae9c2998"
FLOW = ".github/workflows/rust-az-stage28-domain.yml"
CALL = ".github/workflows/rust-az-stage28-inherit.yml"
PLAN = "audit/STAGE_28_DISCOVERY14_PLAN.json"
NEW = {FLOW, CALL, "tools/stage28_domain.py", "audit/STAGE_28_DISCOVERY14_DOMAIN_2026-12-12.md",
       "qa/stage28_domain/Cargo.lock", "qa/stage28_domain/Cargo.toml", "qa/stage28_domain/src/lib.rs"}


def oracle():
    # Yalnız müqavilədəki 48 şahid. Böyük dövrləri təqlid etmirik.
    result = []
    count = [0, 0, 0, 0]
    inputs = itertools.product((M-1, M, M+1, M+2, 2*M, 2*M+1), (1, 2, M-1, M), (-1, 1))
    for i, (n, x, step) in enumerate(inputs, 1):
        wide = n > M
        space = M*M if wide else M
        value = x + ((x-1+step) % M)*M if wide else x
        limit = space - space % n
        for k in range(3):
            if value <= limit:
                break
            value = (value-1+step) % space + 1
        else:
            raise ValueError("nəzarət həddi")
        rank = (value-1) % n + 1
        legacy, short = ("NONE", "NONE") if wide else ((x-1) % n + 1, rank)
        count[wide] += 1
        count[2] += k > 0
        count[3] += not wide and legacy != short
        result.append("\t".join(map(str, ("DISCOVERY14_ROW", i, n, x, step, legacy, short, rank))))
    need(count == [16, 32, 6, 1], "matris")
    return result


def check_native(files):
    out = files["normal.txt"].decode()
    rows = [s[s.index("DISCOVERY14_ROW"): ] for s in out.splitlines() if "DISCOVERY14_ROW" in s]
    need(rows == oracle(), "sıra, sahə və dərəcə")
    need("1 passed; 0 failed; 1 ignored" in out, "adi sınaq")
    red = files["strict.txt"].decode()
    need(files["strict.exit"] == b"101\n" and files["normal.exit"] == b"0\n", "çıxış")
    for text in ("DISCOVERY14_SHORT_DOMAIN", "strict_short_domain", "assertion", "None",
                 f"Some({M+1})", "0 passed; 1 failed", "FAILED"):
        need(text in red, text)
    need(files["toolchain.txt"].startswith(b"rustc 1.100.1 ") and
         b"cargo 1.100.1 " in files["toolchain.txt"], "alətlər")
    return ("STAGE28_DOMAIN=PASS ROWS=48 SHORT=16 UNSUPPORTED=32 REJECTIONS=6 "
            "STRICT_RED=101 PATCH14_IMPLEMENTED=NO\n").encode()


def plan(candidate, snap):
    paths = prev.workflow_paths(snap)
    changes = {}
    for n, name in paths.items():
        text = git("show", BASE + ":" + name).decode()
        # Stage27 keçidinin dəqiq predikatı və tarixi işlər toxunulmaz qalır.
        need(text.count("  varis27:\n") == 1, name)
        historical = "    if: github.event_name != 'push' || github.event.before != '87eb97157f157a447a55d94426d520bea68b8b2f'"
        need(text.count(historical) == 1, name)
        condition = f"github.event_name == 'push' && github.event.before == '{candidate}'"
        job = f"""  varis28:
    if: {condition}
    uses: ./{CALL}
    with:
      stage: '{n:02d}'
"""
        text = text.replace("  varis27:\n", job + "  varis27:\n")
        text = text.replace(historical, historical + f" && github.event.before != '{candidate}'")
        changes[name] = text.encode()
    meta = git("show", BASE + ":" + META).decode()
    for old, new in [
        ("CURRENT_STAGE=27", "CURRENT_STAGE=28"),
        ("CURRENT_KIND=PATCH13", "CURRENT_KIND=DISCOVERY14"),
        ("LAST_COMPLETED_STAGE=27", "LAST_COMPLETED_STAGE=28"),
        ("PATCH13_STAGE27_ACCEPTED_READY_STAGE28", "DISCOVERY14_STAGE28_ACCEPTED_READY_STAGE29")
    ]:
        need(meta.count(old) == 1, old)
        meta = meta.replace(old, new)
    need("STAGE27_CLOSURE=ACCEPTED" in meta and "CURRENT_PATCH=PATCH13" in meta, META)
    changes[META] = (meta.split("# SUCCESSOR_GATE_VALIDATOR_REVISION=")[0] + f"""STAGE28_DISCOVERY14_SCOPE=QA_ONLY_SHORT_DOMAIN
STAGE28_NATIVE_HEAD={candidate}
STAGE28_STRICT_RED=CONFIRMED_EXIT101
STAGE28_CLOSURE=ACCEPTED
PATCH14_IMPLEMENTED=NO
# SUCCESSOR_GATE_VALIDATOR_REVISION=14 (Stage28 seçim sahəsi)
""").encode()
    changes[PLAN] = encode(dict(candidate=candidate, base=BASE, project=prev.PROJECT,
                                sha256={p: sha(v) for p, v in changes.items()}))
    return changes


def controls(candidate, expected, changes):
    bad = [("SHA", "0"*40, expected)]
    for key in (b"CURRENT_STAGE=28", b"CURRENT_KIND=DISCOVERY14", b"LAST_COMPLETED_STAGE=28",
                b"STAGE28_STRICT_RED=CONFIRMED_EXIT101", b"STAGE28_CLOSURE=ACCEPTED",
                b"PATCH14_IMPLEMENTED=NO", b"WIDE_SELECTION_MODIFIED=NO"):
        bad.append((key.decode(), candidate, {**expected, META: entry(changes[META].replace(key, b"x"))}))
    for name in ("src/lib.rs", "tests/support/normative_oracle.rs", "CANONICAL_NAMES_LOCK.sha256",
                 "qa/stage26_biased_modulo/src/lib.rs", "qa/stage27_canonical_ring/src/lib.rs",
                 prev.PLAN, *sorted(NEW), *sorted(changes)):
        need(name in expected, name)
        bad.append((name, candidate, {**expected, name: entry(b"x")}))
    bad += [("əlavə", candidate, {**expected, "x": entry(b"x")}),
            ("silinmə", candidate, {k: v for k, v in expected.items() if k != FLOW}),
            ("rejim", candidate, {**expected, META: expected[META].replace("100644", "100755")})]
    for key, ref, snapshot in bad:
        try:
            exact(candidate, ref, expected, snapshot)
        except ValueError:
            continue
        raise ValueError(key)
    return [key for key, _, _ in bad]


def verify(candidate, changes, target):
    runs = api(f"actions/runs?head_sha={candidate}&event=push&per_page=100")["workflow_runs"]
    found = {}
    for path in (FLOW, ".github/workflows/canonical-names-lock.yml"):
        ids = [r["id"] for r in runs if r["path"] == path and r["head_sha"] == candidate]
        need(len(ids) == 1, path)
        found[path] = dict(run=ids[0], job=prev.run_info(ids[0], candidate))
    run = found[FLOW]["run"]
    artifacts = api(f"actions/runs/{run}/artifacts")["artifacts"]
    need(len(artifacts) == 1 and artifacts[0]["name"] == "rust-az-stage28-domain", "arxiv")
    a = artifacts[0]
    raw = api(f"actions/artifacts/{a['id']}/zip", True)
    need(len(raw) == a["size_in_bytes"] and "sha256:"+sha(raw) == a["digest"], "SHA256")
    files = archive(raw)
    report = json.loads(files["report.json"])
    need(report["head"] == candidate and report["target"] == target, "ağac")
    need(files["plan.json"] == changes[PLAN] and files["result.txt"] == check_native(files), "nəticə")
    found[FLOW].update(artifact=a["id"], sha256=sha(raw), size=len(raw))
    (E / "verified.json").write_bytes(encode(found))


def run(mode, stage=None):
    if mode == "oracle":
        result = check_native({p.name: p.read_bytes() for p in E.iterdir()})
        (E / "result.txt").write_bytes(result)
        print(result.decode().strip())
        return
    head, before = rev("HEAD"), os.environ["BEFORE"]
    need(os.environ["GITHUB_REPOSITORY"] == prev.REPO and os.environ["GITHUB_REF_NAME"] == prev.BRANCH, "budaq")
    need(os.environ["GITHUB_SHA"] == head and os.environ["GITHUB_RUN_ATTEMPT"] == "1", "icra")
    need(git("show", "-s", "--format=%P", head).decode().strip() == before, "valideyn")
    first = before == BASE
    candidate = head if first else before
    need(git("show", "-s", "--format=%P", candidate).decode().strip() == BASE, "namizəd")
    need(rev(BASE+"^") == ACCEPTED and rev(ACCEPTED+"^{tree}") ==
         "761be74e83af77b3df4ba5bcbd118419319a5e21", "Stage27")
    snap, prior = tree(candidate), tree(BASE)
    need(set(snap)-set(prior) == NEW and all(snap.get(k) == v for k, v in prior.items()), "dəyişiklik")
    need(all(snap[k].startswith("100644 blob ") for k in NEW), "rejim")
    need(rev(candidate+":tests/support/normative_oracle.rs") == "8881f34deadecf43a2c897088b791f4892a160db", "istinad")
    changes = plan(candidate, snap)
    target = prev.simulate(candidate, changes) if first else rev("HEAD^{tree}")
    expected = {**snap, **{k: entry(v) for k, v in changes.items()}}
    exact(candidate, head if first else before, expected, tree(target))
    negative = controls(candidate, expected, changes)
    if mode == "apply":
        need(first and not git("status", "--porcelain") and Path(stage).read_bytes() == changes[PLAN], "plan")
        for name, data in changes.items():
            Path(name).write_bytes(data)
        return
    E.mkdir(exist_ok=True)
    if mode == "inherit":
        need(not first and stage in {f"{n:02d}" for n in prev.workflow_paths(snap)}, "sələf")
    else:
        need(mode == "proof", "yoxlama")
        if first:
            (E/"plan.json").write_bytes(changes[PLAN])
        else:
            verify(candidate, changes, target)
    report = dict(project=prev.PROJECT, head=head, before=before, candidate=candidate, mode=mode,
                  target=target, tree=rev("HEAD^{tree}"), run=os.environ["GITHUB_RUN_ID"], attempt=1,
                  candidate_only=first, stage=stage, negative=negative, plan=sha(changes[PLAN]),
                  production_changed=False, wide_changed=False, patch14=False)
    (E/"report.json").write_bytes(encode(report))
    print(f"STAGE28_TREE_GATE=PASS HEAD={head} STAGE={stage} NEGATIVE={len(negative)}")


if __name__ == "__main__":
    run(*sys.argv[1:])
