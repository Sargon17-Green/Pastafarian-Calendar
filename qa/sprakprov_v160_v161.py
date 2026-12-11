#!/usr/bin/env python3
"""Samanlikn låste AWK-prøver for plasseringa av V161 og grensene V161/V160."""
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import time

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(10000)

M = (1 << 127) - 1
BASE = "613db0f738c773ea06cf7a75e674ba4ba455c0f9"
BASE_TREE = "cfcfc0cc77d12372db7c8a87aed6f57c540ed401"
SOURCE = "tests/awk_boundary_regression.awk"
REVISION_FILE = "qa/sprakprov_v160_v161_revisjonar.json"
RED = "C161-placement"
RED_PATH = "sprakprov/C161-placement.awk"
RED_LINE = 7567
SCAR = "# Mellomlagra V161-prøver utanfor BEGIN; berre ein isolert tilbakeføringskandidat."
SCHEMA = "awk-mixed-qa-v068-1"

PINS = {
    "B": (
        "ccee72b2c4c594f2afaf398d9692ba49c885edc5957b69348ceb276c52da4ca8",
        "a81f7c101549fd6081fd71e07e1b211f25d9f327f8993cb4e8dacd17092f3b72",
    ),
    "C161-placement": (
        "6f005583f5cbef4554e41658ca65b9236485365d2dc3bf49f2cf8114d7cd2ce3",
        "6f005583f5cbef4554e41658ca65b9236485365d2dc3bf49f2cf8114d7cd2ce3",
    ),
    "D161-placement": (
        "a707fadfe2a9b53b6749e6d2320c11b201acfdb9ab0b9416cd2907d5192c0d86",
        "5cc2af08507f3395264ded8563c9b92ea8d2148593a577c19c1f930607d67596",
    ),
    "C161-addition": (
        "4d3f2a7729b66eb76b7adf9a75d99962a94533e64819a51730f589a463335bcd",
        "1db3567fb25a6540b1853d0fca0dd7a9d9a9a8830ee6355d870c33f4b60dfd38",
    ),
    "D161-addition": (
        "5f35045acdb6e360941c7ab967e619a6e210e73c805213449259182b5cd7e008",
        "7fae87308171af7c082d5dffdb845eac9b558f3c10eb05b26cc9917fdf14736e",
    ),
    "C160": (
        "284596b6a95c594be5b4204d47e36ae03b6b463d9929d63210b7382ee201047b",
        "c9219256282f77453dabc5be854a2c50c892213e894f2a17ddf70aa8638dbb8d",
    ),
    "D160": (
        "e9438a419090526676c2dfe6742233c560a75df0e1647bd23e97910520c98453",
        "d26564d295869ba509e9e52c318f5d4e8b3245cbc4f005aa06ac69577d5e546e",
    ),
}
NAMES = tuple(PINS)
TOTALS = {"rows": 424, "powers": 108, "routes": 174, "transcript_lines": 712, "expected_red": 1}
QA_FILES = frozenset((
    "qa/sprakprov_v160_v161.py",
    REVISION_FILE,
    ".github/workflows/sprakprov-v160-v161.yml",
))
BASE_FILES = (
    "src/bigint.awk",
    "src/normative_oracle.awk",
    "CANONICAL_NAMES_LOCK.sha256",
    "docs/SOURCE_LANGUAGE_CATALOG.md",
    "src/source_language_catalog.awk",
    ".github/workflows/canonical-names-lock.yml",
)
FIELDS = (
    "FIFTY_EIGHTH", "FIFTY_NINTH", "SIXTIETH", "SIXTY_FIRST",
    "SIXTY_SECOND", "SIXTY_THIRD", "SIXTY_FOURTH", "SIXTY_FIFTH",
    "SIXTY_SIXTH", "SIXTY_SEVENTH", "SIXTY_EIGHTH", "SIXTY_NINTH",
    "SEVENTIETH", "SEVENTY_FIRST", "SEVENTY_SECOND", "SEVENTY_THIRD",
    "SEVENTY_FOURTH", "SEVENTY_FIFTH", "SEVENTY_SIXTH",
)

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "Duplisert JSON-nøkkel: " + key)
        out[key] = value
    return out

def read_json(raw):
    return json.loads(
        raw,
        object_pairs_hook=unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Ugyldig JSON-konstant: " + value)),
    )

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], timeout=60)

def parent(repo, revision):
    return git(repo, "rev-list", "--parents", "-n", "1", revision).decode().split()[1:]

def changes(repo, start, end):
    return frozenset(
        item.decode()
        for item in git(repo, "diff", "--name-only", "-z", start, end).split(b"\0")
        if item
    )

def once(text, old, new):
    require(text.count(old) == 1, "Ankeret manglar eller er ikkje eintydig: " + old[:100])
    return text.replace(old, new, 1)

def variable(number):
    return "WIDE_HUNDRED_" + FIELDS[number - 158]

def labels(number):
    if number <= 173:
        return (
            f"brei grense ved opphavleg M^{number} ({number} siffer)",
            f"brei avvising framover ved opphavleg M^{number}+1 ({number + 1} siffer)",
            f"brei godkjenning bakover ved opphavleg M^{number}+1 ({number + 1} siffer)",
            f"brei omslag framover ved opphavleg M^{number}+1 ({number + 1} siffer)",
        )
    return (
        f"vid opphavleg {number}-siffergrense",
        f"vid opphavleg {number + 1}-siffer avvising framover",
        f"vid opphavleg {number + 1}-siffer godkjenning bakover",
        f"vid opphavleg {number + 1}-siffer omslag framover",
    )

def values(number):
    def horner(coefficients):
        result = 0
        for coefficient in reversed(coefficients):
            result = result * M + coefficient
        return result
    return (
        horner([i - number for i in range(number)] + [1]),
        1,
        horner([number + 1, -2] + [-i for i in range(2, number)] + [1]),
        horner([1 - number, 1] + [i - 1 for i in range(2, number)]),
    )

def expected_lines(name):
    require(name in NAMES and name != RED, "Ingen positiv utskrift ved venta syntaksfeil")
    lines = []
    for number in range(159, 177):
        if number == 159 and name in ("C160", "D160"):
            lines.append("VEG|160|" + ("0" if name == "C160" else "2"))
            if name == "C160":
                continue
            lines.append("NY|160")
        if number == 160 and name in ("D161-placement", "C161-addition", "D161-addition", "C160", "D160"):
            if name != "D161-placement":
                lines.append("VEG|tillegg161|" + ("0" if name == "C161-addition" else "2"))
                if name == "C161-addition":
                    continue
                lines.append("NY|tillegg161")
            lines.extend(("VEG|plass161|2", "NY|plass161"))
        if 161 <= number <= 173:
            lines.extend((f"VEG|{number + 1}|2", f"NY|{number + 1}"))
        for label, value in zip(labels(number), values(number)):
            lines.append(f"PROV|{label}|{value}|{value}")
    lines.extend(f"POTENS|{number}|{M ** number}" for number in range(159, 177))
    rows = sum(line.startswith("PROV|") for line in lines)
    lines.append(f"BESTÅTT: {rows} innebygde AWK-grensepåstandar")
    return lines

def counts(lines):
    return {
        "rows": sum(line.startswith("PROV|") for line in lines),
        "powers": sum(line.startswith("POTENS|") for line in lines),
        "routes": sum(line.startswith(("VEG|", "NY|", "GAMAL|")) for line in lines),
    }

def route(tail, function, tag, depth=4):
    anchor = " " * depth + f"if ({function}() == 1) {{\n"
    return once(
        tail,
        anchor,
        " " * depth + f'printf "VEG|{tag}|%d\\n", {function}()\n' + anchor,
    )

def entered(prefix, function, tag):
    anchor = f"function {function}() {{\n"
    return once(prefix, anchor, anchor + f'    print "NY|{tag}"\n')

def build(source, name):
    require(name in NAMES, "Ukjend kandidat")
    if name == RED:
        return source
    begin = source.index("BEGIN {\n")
    anchor = (
        "    if (sprakveg_v160() == 1) {\n"
        if name in ("C160", "D160")
        else "    # Overgang frå 159 til 160 siffer ved M=2^127−1 (V160).\n"
    )
    require(source[begin:].count(anchor) == 1, "Ugyldig startanker for V160")
    start = source.index(anchor, begin)
    prefix, tail = source[:begin], source[start:]
    prefix = once(prefix, "    CASES++\n", '    CASES++\n    printf "PROV|%s|%s|%s\\n", label, actual, expected\n')
    if name in ("C160", "D160"):
        tail = route(tail, "sprakveg_v160", "160")
        if name == "D160":
            prefix = entered(prefix, "sprakny_v160", "160")
    if name == "D161-placement":
        tail = route(tail, "sprakplass_v161", "plass161")
        prefix = entered(prefix, "sprakflytt_v161", "plass161")
    elif name in ("C161-addition", "D161-addition", "C160", "D160"):
        tail = route(tail, "spraktillegg_v161", "tillegg161")
        if name != "C161-addition":
            prefix = entered(prefix, "spraktilleggny_v161", "tillegg161")
            anchor = "    if (sprakplass_v161() == 2) sprakflytt_v161()\n"
            prefix = once(
                prefix,
                anchor,
                '    printf "VEG|plass161|%d\\n", sprakplass_v161()\n' + anchor,
            )
            prefix = entered(prefix, "sprakflytt_v161", "plass161")
    for version in range(162, 175):
        tail = route(tail, f"sprakveg_v{version}", str(version))
        prefix = entered(prefix, f"sprakny_v{version}", str(version))
    powers = "".join(
        f'    printf "POTENS|{number}|%s\\n", {variable(number)}\n'
        for number in range(159, 177)
    )
    tail = once(tail, "    if (FAILURES) {\n", powers + "    if (FAILURES) {\n")
    return (
        prefix
        + f'BEGIN {{\n    oracle_init()\n    M="{M}"\n    {variable(158)}="{M ** 158}"\n'
        + tail
    )

def validate(repo, revisions, head):
    require(isinstance(revisions, dict) and set(revisions) == set(NAMES), "Feil revisjonsliste")
    require(
        all(isinstance(value, str) and re.fullmatch("[a-f0-9]{40}", value) and value != "0" * 40
            for value in revisions.values()),
        "Ugyldig revisjonsidentitet",
    )
    require(revisions["B"] == BASE and len(set(revisions.values())) == 7, "Feil grunnlag eller duplikat")
    require(git(repo, "rev-parse", "HEAD").decode().strip() == head, "Arbeidstreet har feil HEAD")
    require(not git(repo, "status", "--porcelain", "--untracked-files=all"), "Arbeidstreet er ikkje reint")
    require(git(repo, "rev-parse", BASE + "^{tree}").decode().strip() == BASE_TREE, "Grunntreet avvik")
    require(parent(repo, head) == [revisions["D160"]], "Feil forelder for prøvekommitten")
    require(changes(repo, revisions["D160"], head) == QA_FILES, "Uventa endring i prøvekommitten")
    for path in BASE_FILES:
        require((repo / path).read_bytes() == git(repo, "show", BASE + ":" + path), "Grunnfila avvik: " + path)
    for line in (repo / "CANONICAL_NAMES_LOCK.sha256").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, path = line.split(maxsplit=1)
        require(sha(git(repo, "show", BASE + ":" + path)) == expected, "Namnelåsen avvik: " + path)
    candidates = {}
    for index, name in enumerate(NAMES):
        revision = revisions[name]
        if index:
            previous = revisions[NAMES[index - 1]]
            require(parent(repo, revision) == [previous], "Feil forelder: " + name)
            require(changes(repo, previous, revision) == {SOURCE}, "Uventa endra fil: " + name)
        require(
            changes(repo, BASE, revision) == (set() if not index else {SOURCE}),
            "Uventa skilnad frå grunnlaget: " + name,
        )
        source = git(repo, "show", revision + ":" + SOURCE)
        instrumented = build(source.decode("utf-8", "strict"), name).encode("utf-8")
        require(
            (sha(source), sha(instrumented)) == PINS[name],
            "Kjelde- eller prøvegibog avvik: " + name,
        )
        candidates[name] = (source, instrumented)
    return candidates

def red_diagnostics(source, stderr):
    text = source.decode("utf-8", "strict")
    require(text.count(SCAR) == 1, "Manglar eintydig feilplassert blokk")
    lines = text.splitlines()
    start = lines.index(SCAR)
    loop_lines = {
        index + 1: line.strip()
        for index, line in enumerate(lines)
        if index > start and re.fullmatch(r"    for \(QA_I=[012];QA_I<160;QA_I\+\+\) \{", line)
    }
    require(len(loop_lines) == 3 and min(loop_lines) == RED_LINE, "Linjenummera til dei feilplasserte løkkene avvik")
    diagnostic = stderr.decode("utf-8", "strict")
    require(diagnostic.endswith("\n"), "Siste linjeskift manglar i feilmeldinga")
    reported = []
    pending = None
    for line in diagnostic.splitlines():
        match = re.fullmatch(
            r"(?:awk|mawk|gawk): " + re.escape(RED_PATH) + r":\s*(?:line\s+)?(\d+):\s*(.*)",
            line,
        )
        require(match is not None, "Feilmelding utan samband med løkkene: " + line[:120])
        number, message = int(match[1]), match[2].strip()
        require(number in loop_lines, "Syntaksfeil på ei anna linje")
        if message == loop_lines[number]:
            require(pending is None, "Ufullstendig kjeldediagnostikk")
            pending = number
        elif re.fullmatch(r"\^?\s*syntax error(?: at or near for)?", message):
            require(pending is None or pending == number, "Peikaren samsvarar ikkje med kjeldelinja")
            require(number not in reported, "Duplisert syntaksdiagnostikk")
            pending = None
            reported.append(number)
        else:
            raise ValueError("Uventa syntaksdiagnostikk: " + message[:120])
    require(
        pending is None and reported and reported[0] == RED_LINE and reported == sorted(reported),
        "Første syntaksfeil manglar, eller rekkjefølgja er feil",
    )
    return reported

def limit_memory():
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))

def write_report(path, report):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)

def run_candidates(repo, revisions, head, run_id, candidates):
    require(type(run_id) is int and run_id > 0, "Ugyldig køyringsnummer")
    require(set(candidates) == set(NAMES), "Manglande kandidat")
    output_dir = repo / "sprakprov"
    output_dir.mkdir(exist_ok=False)
    report = {
        "schema": SCHEMA,
        "workflow_sha": head,
        "run_id": run_id,
        "candidates": {},
        "totals": dict.fromkeys(TOTALS, 0),
    }
    write_report(output_dir / "rapport.json", report)
    for name in NAMES:
        source, instrumented = candidates[name]
        (output_dir / (name + ".kjelde.awk")).write_bytes(source)
        (output_dir / (name + ".awk")).write_bytes(instrumented)
    for name in NAMES:
        source, instrumented = candidates[name]
        started = time.monotonic()
        try:
            process = subprocess.run(
                ["awk", "-f", "src/bigint.awk", "-f", "src/normative_oracle.awk", "-f", "sprakprov/" + name + ".awk"],
                cwd=repo,
                input=b"",
                capture_output=True,
                timeout=30 if name == RED else 1800,
                env={**os.environ, "LC_ALL": "C"},
                preexec_fn=limit_memory,
            )
            stdout, stderr, exit_code = process.stdout, process.stderr, process.returncode
        except subprocess.TimeoutExpired as error:
            stdout, stderr, exit_code = error.stdout or b"", error.stderr or b"", 124
        seconds = round(time.monotonic() - started, 3)
        (output_dir / (name + ".ut")).write_bytes(stdout)
        (output_dir / (name + ".feil")).write_bytes(stderr)
        lines = stdout.decode("utf-8", "replace").splitlines()
        record = {
            "revision": revisions[name],
            "source_blob": blob(source),
            "source_sha256": sha(source),
            "qa_sha256": sha(instrumented),
            "stdout_sha256": sha(stdout),
            "stderr_sha256": sha(stderr),
            "exit": exit_code,
            "seconds": seconds,
            **counts(lines),
            "transcript_lines": len(lines),
            "parser_line": None,
        }
        report["candidates"][name] = record
        write_report(output_dir / "rapport.json", report)
        if name == RED:
            require(source == instrumented and exit_code in (1, 2) and stdout == b"" and stderr, "Venta syntaksfeil uteblei")
            diagnostics = red_diagnostics(source, stderr)
            record["parser_line"] = diagnostics[0]
            report["totals"]["expected_red"] += 1
        else:
            expected = ("\n".join(expected_lines(name)) + "\n").encode()
            require(exit_code == 0 and stderr == b"" and stdout == expected, "Prøvinga avvik: " + name)
        for key in ("rows", "powers", "routes", "transcript_lines"):
            report["totals"][key] += record[key]
        write_report(output_dir / "rapport.json", report)
        print(name, "stadfesta", seconds, flush=True)
    require(report["totals"] == TOTALS, "Samla prøvetal avvik")
    require(git(repo, "rev-parse", "HEAD").decode().strip() == head, "HEAD endra under køyringa")
    require(not git(repo, "status", "--porcelain", "--untracked-files=no"), "Sporfesta filer endra under køyringa")
    print("Alle dei låste språkprøvene er stadfesta.", flush=True)
    return report

def main():
    repo = Path.cwd()
    head = os.environ["GITHUB_SHA"]
    run_id = int(os.environ["GITHUB_RUN_ID"])
    require(re.fullmatch("[a-f0-9]{40}", head) is not None, "Ugyldig HEAD")
    revisions = read_json((repo / REVISION_FILE).read_bytes())
    candidates = validate(repo, revisions, head)
    run_candidates(repo, revisions, head, run_id, candidates)

if __name__ == "__main__":
    main()
