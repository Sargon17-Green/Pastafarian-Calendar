#!/usr/bin/env python3
"""Kontroller dei isolerte C/D-para for V160 og V161."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.set_int_max_str_digits(20000)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "qa-output" / "awk-v160-v161"
BASE = "af33959cfdfdf75a153d79d15861c465d95d1dba"
BASE_BLOB = "d5451cc96f8af75407d22ea4b3333fc0f51ad573"
BIGINT_BLOB = "8fe3803e6a2c4c6c7e9608bcb70db89b526e060f"
ORACLE_BLOB = "aa8d40ecc1fb01bb12dba29850890ae479462458"
BRANCH = "qa/awk-nynorsk-cd-v161-place-add-v160-20261211"
TEST_FILE = "tests/awk_boundary_regression.awk"

CANDIDATES = [
    ("C161P", "2745efb94bf0bc3ef45e1a232927db12e3f9ab66",
     "af33959cfdfdf75a153d79d15861c465d95d1dba",
     "C161P: flytt avsluttingskontrollen før V161-blokka"),
    ("D161P", "5afb0933cc8b3d69be9b8faff62d32206bfcc5e3",
     "2745efb94bf0bc3ef45e1a232927db12e3f9ab66",
     "D161P: gjenopprett V161-blokka inne i BEGIN"),
    ("C161", "209fc65388a4467752f4850776e791ef53cb0932",
     "5afb0933cc8b3d69be9b8faff62d32206bfcc5e3",
     "C161: avgrens dei fire V161-påstandane"),
    ("D161", "d6e07f61264016b1d84b2d604c41b23b5321552d",
     "209fc65388a4467752f4850776e791ef53cb0932",
     "D161: gjenopprett dei fire V161-påstandane"),
    ("C160", "b86970daf21c0681af99778eb659fdd6fa872f71",
     "d6e07f61264016b1d84b2d604c41b23b5321552d",
     "C160: avgrens dei fire V160-påstandane"),
    ("D160", "38bbbb78e98e554905cd2a1c77db148960f0cd75",
     "b86970daf21c0681af99778eb659fdd6fa872f71",
     "D160: gjenopprett dei fire V160-påstandane"),
]

ASSERTIONS_161 = [
    '    expect_exact("brei grense ved opphavleg M^160 (160 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTIETH)',
    '    expect_exact("brei avvising framover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, "1")',
    '    expect_exact("brei godkjenning bakover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, EXPECTED_BACK)',
    '    expect_exact("brei omslag framover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, EXPECTED_WRAP)',
]

ASSERTIONS_160 = [
    '    expect_exact("brei grense ved opphavleg M^159 (159 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_NINTH)',
    '    expect_exact("brei avvising framover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, "1")',
    '    expect_exact("brei godkjenning bakover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, EXPECTED_BACK)',
    '    expect_exact("brei omslag framover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, EXPECTED_WRAP)',
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def command(args: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, timeout=timeout, check=False
    )


def git_bytes(revision: str, path: str) -> bytes:
    result = subprocess.run(
        ["git", "show", f"{revision}:{path}"], cwd=ROOT,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False
    )
    require(result.returncode == 0, f"git show feila for {revision}:{path}: {result.stderr.decode(errors='replace')}")
    return result.stdout


def git_blob_sha(data: bytes) -> str:
    result = subprocess.run(
        ["git", "hash-object", "--stdin"], cwd=ROOT, input=data,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
    )
    return result.stdout.decode().strip()


def remove_exact_lines(source: bytes, lines: list[str]) -> bytes:
    result = source
    for line in lines:
        needle = line.encode("utf-8") + b"\n"
        require(result.count(needle) == 1, f"Påstanden finst ikkje nøyaktig éin gong: {line}")
        result = result.replace(needle, b"", 1)
    return result


def parent_of(commit: str) -> str:
    result = command(["git", "rev-list", "--parents", "-n", "1", commit])
    require(result.returncode == 0, f"Kunne ikkje lese forelder for {commit}")
    fields = result.stdout.split()
    require(len(fields) == 2, f"Uventa foreldrestruktur for {commit}: {result.stdout}")
    return fields[1]


def changed_paths(commit: str) -> list[str]:
    result = command(["git", "diff-tree", "--no-commit-id", "--name-only", "-r", commit])
    require(result.returncode == 0, f"Kunne ikkje lese endra filer for {commit}")
    return [line for line in result.stdout.splitlines() if line]


def commit_subject(commit: str) -> str:
    result = command(["git", "show", "-s", "--format=%s", commit])
    require(result.returncode == 0, f"Kunne ikkje lese commit-melding for {commit}")
    return result.stdout.strip()


def horner(coefficients, base: int) -> int:
    value = 0
    for coefficient in coefficients:
        value = value * base + coefficient
    return value


def independent_values(n: int, modulus: int) -> dict[str, int]:
    power = pow(modulus, n)

    boundary_sum = sum((n - i) * pow(modulus, i) for i in range(n))
    boundary_horner = horner(range(1, n + 1), modulus)
    require(boundary_sum == boundary_horner, f"Ulik grensesum ved n={n}")

    backward_sum = sum(i * pow(modulus, i) for i in range(1, n))
    backward_horner = horner(range(n - 1, 0, -1), modulus) * modulus
    require(backward_sum == backward_horner, f"Ulik bakoversum ved n={n}")

    wrap_sum = sum((i - 1) * pow(modulus, i) for i in range(2, n))
    wrap_horner = horner(range(n - 2, 0, -1), modulus) * modulus**2
    require(wrap_sum == wrap_horner, f"Ulik omslagssum ved n={n}")

    return {
        f"V{n + 1}_BOUNDARY": power - boundary_sum,
        f"V{n + 1}_FORWARD_REJECTION": 1,
        f"V{n + 1}_BACKWARD_ACCEPTANCE": power - backward_sum - modulus + (n + 1),
        f"V{n + 1}_FORWARD_WRAP": modulus - (n - 1) + wrap_sum,
    }


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "start.txt").write_text(
        "Kontrollen starta. Full Native-regresjon blir ikkje køyrd på nytt.\n",
        encoding="utf-8"
    )

    head = command(["git", "rev-parse", "HEAD"])
    require(head.returncode == 0, "Kunne ikkje lese HEAD")
    head_sha = head.stdout.strip()
    event_sha = os.environ.get("GITHUB_SHA")
    event_branch = os.environ.get("GITHUB_REF_NAME")
    require(not event_sha or event_sha == head_sha, "GITHUB_SHA samsvarar ikkje med utsjekka HEAD")
    require(not event_branch or event_branch == BRANCH, "Kontrollen køyrer på feil grein")
    require(command(["git", "cat-file", "-e", f"{BASE}^{{commit}}"]).returncode == 0,
            "Den låste D162-basen manglar i historikken")

    base = git_bytes(BASE, TEST_FILE)
    require(git_blob_sha(base) == BASE_BLOB, "Testfila på D162-basen har feil blob-SHA")
    require(b"\r\n" not in base, "Uventa CRLF i den låste testfila")

    bigint = git_bytes(BASE, "src/bigint.awk")
    oracle = git_bytes(BASE, "src/normative_oracle.awk")
    require(git_blob_sha(bigint) == BIGINT_BLOB, "bigint.awk har endra seg frå den låste basen")
    require(git_blob_sha(oracle) == ORACLE_BLOB, "normative_oracle.awk har endra seg frå den låste basen")

    terminal_start = base.rfind(b"    if (FAILURES) {")
    marker = "    # Overgang frå 160 til 161 siffer ved M=2^127−1 (V161).".encode("utf-8")
    marker_at = base.find(marker)
    require(terminal_start >= 0 and marker_at >= 0 and marker_at < terminal_start,
            "Avsluttingsblokka eller V161-ankeret er ikkje eintydig")
    terminal = base[terminal_start:]
    expected_c161p = base[:marker_at] + terminal + base[marker_at:terminal_start]
    expected_c161 = remove_exact_lines(base, ASSERTIONS_161)
    expected_c160 = remove_exact_lines(base, ASSERTIONS_160)

    expected_snapshots = {
        "C161P": expected_c161p,
        "D161P": base,
        "C161": expected_c161,
        "D161": base,
        "C160": expected_c160,
        "D160": base,
    }

    candidate_report = []
    previous = BASE
    for tag, sha, expected_parent, message in CANDIDATES:
        require(expected_parent == previous, f"Feil førehandsdefinert foreldrekjede for {tag}")
        require(parent_of(sha) == expected_parent, f"Feil Git-forelder for {tag}")
        require(changed_paths(sha) == [TEST_FILE], f"{tag} endrar andre filer enn {TEST_FILE}")
        require(commit_subject(sha) == message, f"Uventa commit-melding for {tag}")
        ancestor = command(["git", "merge-base", "--is-ancestor", sha, "HEAD"])
        require(ancestor.returncode == 0, f"{tag} ligg ikkje i HEAD-historikken")
        actual = git_bytes(sha, TEST_FILE)
        expected = expected_snapshots[tag]
        require(actual == expected, f"Innhaldet i {tag} samsvarar ikkje med den definerte transformasjonen")
        candidate_report.append({
            "kandidat": tag,
            "commit": sha,
            "forelder": expected_parent,
            "blob_sha": git_blob_sha(actual),
            "filendringar": changed_paths(sha),
            "byte": len(actual),
            "nøyaktig_transformasjon": True,
        })
        previous = sha

    exit_script = OUTPUT / "avslutt_før_begin.awk"
    exit_script.write_text("BEGIN { exit }\n", encoding="utf-8")
    syntax_report = []
    with tempfile.TemporaryDirectory(prefix="awk-v160-v161-") as temporary:
        temporary_path = Path(temporary)
        for tag, _, _, _ in CANDIDATES:
            candidate_path = temporary_path / f"{tag}.awk"
            candidate_path.write_bytes(expected_snapshots[tag])
            result = command(
                ["awk", "-f", str(exit_script), "-f", str(candidate_path)],
                timeout=60
            )
            expected_failure = tag == "C161P"
            if expected_failure:
                require(result.returncode != 0 and "syntax error" in result.stderr.lower(),
                        "C161P gav ikkje den forventa AWK-syntaksfeilen")
            else:
                require(result.returncode == 0 and not result.stderr,
                        f"{tag} har uventa syntaksfeil: {result.stderr}")
            syntax_report.append({
                "kandidat": tag,
                "forventa_syntaksfeil": expected_failure,
                "exitkode": result.returncode,
                "standardfeil": result.stderr.strip(),
            })

    for line in ASSERTIONS_161:
        encoded = line.encode("utf-8")
        require(base.count(encoded) == 1, "V161-påstanden manglar eller er duplisert")
        require(expected_c161.count(encoded) == 0, "C161 har framleis ein V161-påstand")
    for line in ASSERTIONS_160:
        encoded = line.encode("utf-8")
        require(base.count(encoded) == 1, "V160-påstanden manglar eller er duplisert")
        require(expected_c160.count(encoded) == 0, "C160 har framleis ein V160-påstand")

    modulus = 2**127 - 1
    expected_numeric: dict[str, str] = {}
    numeric_report = {}
    for n in (159, 160):
        values = independent_values(n, modulus)
        for key, value in values.items():
            expected_numeric[key] = str(value)
        numeric_report[f"V{n + 1}"] = {
            "M_potens_siffer": len(str(pow(modulus, n))),
            "grense_siffer": len(str(values[f"V{n + 1}_BOUNDARY"])),
            "avvising": str(values[f"V{n + 1}_FORWARD_REJECTION"]),
            "bakover_siffer": len(str(values[f"V{n + 1}_BACKWARD_ACCEPTANCE"])),
            "omslag_siffer": len(str(values[f"V{n + 1}_FORWARD_WRAP"])),
            "vektet_sum_lik_Horner": True,
            "SHA256": {
                key: hashlib.sha256(str(value).encode()).hexdigest()
                for key, value in values.items()
            },
        }

    probe = f'''BEGIN {{
    M = "{modulus}"
    P158 = "1"
    for (I = 0; I < 158; I++) P158 = bi_mul(P158, M)
    P159 = bi_mul(P158, M)
    P160 = bi_mul(P159, M)

    STREAM_FIRST = bi_sub(M, "159"); STREAM_STEP = 1
    choose_rank_wide(P159)
    printf "V160_BOUNDARY\\t%s\\n", CHOSEN_RANK
    STREAM_FIRST = bi_sub(M, "159"); STREAM_STEP = 1
    choose_rank_wide(bi_add(P159, "1"))
    printf "V160_FORWARD_REJECTION\\t%s\\n", CHOSEN_RANK
    STREAM_FIRST = M; STREAM_STEP = -1
    choose_rank_wide(bi_add(P159, "1"))
    printf "V160_BACKWARD_ACCEPTANCE\\t%s\\n", CHOSEN_RANK
    STREAM_STEP = 1
    choose_rank_wide(bi_add(P159, "1"))
    printf "V160_FORWARD_WRAP\\t%s\\n", CHOSEN_RANK

    STREAM_FIRST = bi_sub(M, "160"); STREAM_STEP = 1
    choose_rank_wide(P160)
    printf "V161_BOUNDARY\\t%s\\n", CHOSEN_RANK
    STREAM_FIRST = bi_sub(M, "160"); STREAM_STEP = 1
    choose_rank_wide(bi_add(P160, "1"))
    printf "V161_FORWARD_REJECTION\\t%s\\n", CHOSEN_RANK
    STREAM_FIRST = M; STREAM_STEP = -1
    choose_rank_wide(bi_add(P160, "1"))
    printf "V161_BACKWARD_ACCEPTANCE\\t%s\\n", CHOSEN_RANK
    STREAM_STEP = 1
    choose_rank_wide(bi_add(P160, "1"))
    printf "V161_FORWARD_WRAP\\t%s\\n", CHOSEN_RANK
}}'''
    probe_path = OUTPUT / "uavhengig_awktalproving.awk"
    probe_path.write_text(probe, encoding="utf-8")
    probe_result = command(
        ["awk", "-f", "src/bigint.awk", "-f", "src/normative_oracle.awk", "-f", str(probe_path)],
        timeout=1500
    )
    (OUTPUT / "awktalproving_stdout.txt").write_text(probe_result.stdout, encoding="utf-8")
    (OUTPUT / "awktalproving_stderr.txt").write_text(probe_result.stderr, encoding="utf-8")
    require(probe_result.returncode == 0, f"AWK-talprøvinga feila med exit {probe_result.returncode}")
    require(not probe_result.stderr, "AWK-talprøvinga skreiv til standardfeil")

    actual_numeric = {}
    for line in probe_result.stdout.splitlines():
        fields = line.split("\t", 1)
        require(len(fields) == 2, f"Ugyldig AWK-resultatlinje: {line[:80]}")
        key, value = fields
        require(key not in actual_numeric, f"Duplisert AWK-resultat: {key}")
        actual_numeric[key] = value
    require(actual_numeric == expected_numeric, "AWK-resultata samsvarar ikkje med den uavhengige Python-orakelen")

    report = {
        "grein": BRANCH,
        "HEAD": head_sha,
        "D162_basis": BASE,
        "basis_testblob": BASE_BLOB,
        "produksjonsblob_bigint": BIGINT_BLOB,
        "orakelblob": ORACLE_BLOB,
        "kandidatar": candidate_report,
        "syntakskontroll": syntax_report,
        "talprøving": numeric_report,
        "påstandstal": {
            "D162_full_Native": 731,
            "C161_forventa_etter_fjerning_av_fire": 727,
            "C160_forventa_etter_fjerning_av_fire": 727,
            "merknad": "727 er statisk avleidd; full Native-køyring av C/D-kandidatane er ikkje utført.",
        },
        "Native_status": "D162-basisen er godkjend separat; kandidatane er berre statisk og målretta talprøvde her.",
    }
    (OUTPUT / "kontroll.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# Kontroll av C/D-para for V160 og V161",
        "",
        f"- Grein: {BRANCH}",
        f"- HEAD: {head_sha}",
        f"- Låst D162-basis: {BASE}",
        "- Seks kandidatcommittar er stadfesta i rett foreldrekjede.",
        "- Alle seks endrar berre tests/awk_boundary_regression.awk.",
        "- D-kandidatane gjenopprettar basisfila byte for byte.",
        "- C161P gir den forventa syntaksfeilen; dei fem andre filene blir syntakskontrollerte utan å køyre den lange BEGIN-blokka.",
        "- Python-heiltalsorakelet og AWK-kjerneprøva samsvarar for alle åtte V160/V161-resultata.",
        "",
        "## Uavhengige desimallengder",
        "",
        "| Overgang | Grense | Bakoveraksept | Framoveravvising | Framoveromslag |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, values in numeric_report.items():
        lines.append(
            f"| {name} | {values['grense_siffer']} | {values['bakover_siffer']} | "
            f"{values['avvising']} | {values['omslag_siffer']} |"
        )
    lines.extend([
        "",
        "## Avgrensing",
        "",
        "Dette er ikkje ein ny full Native-regresjon. D162-basisen har allereie ei godkjend 731/731-køyring; C/D-kandidatane er kontrollerte med eksakt transformasjon, syntaks og sjølvstendig heiltalsorakel.",
        "",
    ])
    (OUTPUT / "kontrollrapport.md").write_text("\n".join(lines), encoding="utf-8")

    print("BESTÅTT: 6 C/D-committar, 6/6 filkontrollar, 1 forventa syntaksfeil og 5/5 gyldige syntaksvariantar.")
    print("BESTÅTT: 8/8 AWK-resultat samsvarar med uavhengig Python-heiltalsorakel.")
    print("D162-basisen er 731/731 godkjend; ingen ny full Native-køyring er utført på kandidatane.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / "feil.txt").write_text(str(error) + "\n", encoding="utf-8")
        print(f"FEIL: {error}", file=sys.stderr)
        raise
