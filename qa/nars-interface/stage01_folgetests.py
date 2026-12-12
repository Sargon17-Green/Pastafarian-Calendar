#!/usr/bin/env python3
"""Begrenzte QA-Diagnose der beiden Folgetests. Keine Abnahme von Stufe 1."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys

import stage01_authorized_import as base
from stage01_authorized_source import SOURCE_COMMIT, fx_definition_lines, load_locked_sources
from stage01_fx_prefix_probe import nested_fx_expression
from stage01_ownership_line59_shim import SETUP_PREFIX, _codes, _decode_codes, split_setup_transport

SCHEMA = "APL_GERMAN_STAGE01_FOLGETESTS_V1"
JAHR_SCHEMA = "APL_GERMAN_STAGE01_JAHR_V1"
JAHRESRUFE = {
    153: ("  anchorAgain←Year5000 FOUNDATION_DAY", "  anchorAgain←QAS01Jahr FOUNDATION_DAY"),
    156: ("  nextYear←FOUNDATION_DAY NextYear anchor", "  nextYear←FOUNDATION_DAY QAS01Weiter anchor"),
    162: ("  previousYear←FOUNDATION_DAY PreviousYear anchor", "  previousYear←FOUNDATION_DAY QAS01Zurueck anchor"),
}
TESTS = (
    ("oracle", "RunStage01OracleStateTests", "QAS01OracleTraceMain", "R", 99, 143, 36),
    ("year", "RunStage01YearTests", "QAS01YearTraceMain", "Y", 145, 169, 21),
)
INIT = ("SourceLanguageCatalogInit", "MonsterBootstrapInit", "OracleInit", "Stage01FixturesInit")
PREFIX = "⎕EC ⎕UCS "
SEP = " ⋄ "


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _definition(block: dict, spec: tuple, kopf: str, jahr: bool = False) -> tuple[list[str], dict]:
    _, name, alias, buchstabe, anfang, ende, anzahl = spec
    if (block["path"], block["name"], block["start_line"], block["end_line"]) != (
            "test/stage01_tests.apl", name, anfang, ende):
        raise ValueError("QUELLANKER")
    original = fx_definition_lines(block)
    if not original[0].startswith(name + ";") or len(original) != ende - anfang:
        raise ValueError("QUELLKOPF")
    zeilen = [alias + original[0][len(name):]]
    tokens, zuordnung = [], []
    for i, zeile in enumerate(original[1:], 1):
        if not zeile.strip():
            zeilen.append(zeile)
            continue
        if "⋄" in zeile or zeile.lstrip().startswith((":", "⍝")) or "QAS01" in zeile:
            raise ValueError("UNERWARTETE_ANWEISUNG")
        n = len(zuordnung) + 1
        start, schluss = (f"{buchstabe}{n:03d}{s}" for s in "SE")
        tokens.extend((start, schluss))
        zeilen.append(f"  QAS01T '{start}'")
        ausgabe = zeile
        if anfang + i == 130:
            if start != "R027S" or not zeile.startswith("  AssertTrue (⊂2=⍴sauceB) "):
                raise ValueError("FORMANKER_ORAKEL")
            zeilen.append("  QAS01Form←⍴sauceB")
            ausgabe = zeile.replace("(⊂2=⍴sauceB)", "(⊂(,2)≡⍴sauceB)", 1)
        elif anfang + i == 147:
            if start != "Y002S" or zeile != "  anchor←Year5000 FOUNDATION_DAY":
                raise ValueError("ANKER_JAHR")
            ausgabe = "  anchor←QAS01Jahr FOUNDATION_DAY"
        elif jahr and anfang + i in JAHRESRUFE:
            erwartet, ausgabe = JAHRESRUFE[anfang+i]
            if zeile != erwartet:
                raise ValueError("JAHRESAUFRUF")
        zeilen.extend((ausgabe, f"  QAS01T '{schluss}'"))
        zuordnung.append(dict(ordinal=n, source_line=anfang+i, statement=zeile.strip(),
                              start_token=start, end_token=schluss))
    muster = re.compile(r"  QAS01T '([RY][0-9]{3}[SE])'")
    rueck = [name + zeilen[0][len(alias):]]
    ist = []
    for zeile in zeilen[1:]:
        treffer = muster.fullmatch(zeile)
        if treffer:
            ist.append(treffer[1])
        elif zeile != "  QAS01Form←⍴sauceB":
            if jahr and anfang + len(rueck) in JAHRESRUFE:
                erwartet, aliasruf = JAHRESRUFE[anfang+len(rueck)]
                if zeile != aliasruf:
                    raise ValueError("RUECKVERGLEICH_JAHRESAUFRUF")
                zeile = erwartet
            rueck.append(zeile.replace("(⊂(,2)≡⍴sauceB)", "(⊂2=⍴sauceB)", 1)
                         .replace("anchor←QAS01Jahr FOUNDATION_DAY", "anchor←Year5000 FOUNDATION_DAY", 1))
    if rueck != original or ist != tokens or len(tokens) != 2 * anzahl:
        raise ValueError("RUECKREKONSTRUKTION")
    teile = [zeilen[i:i+12] for i in range(0, len(zeilen), 12)]
    if any(len(teil) < 2 for teil in teile):
        raise ValueError("EINZELZEILE_IM_FX_BLOCK")
    stamm = alias.removesuffix("Main")
    namen = [f"{stamm}Part{i:02d}" for i in range(len(teile))]
    anweisungen = [v + "←" + nested_fx_expression(t) for v, t in zip(namen, teile)]
    anweisungen.append(stamm + "Def←" + ",".join(namen))
    return anweisungen, dict(name=name, alias=alias, trace_header=kopf + f"ALIAS={alias}|",
                             tokens=tokens, source_map=zuordnung, statement_count=anzahl,
                             definition_lines=len(zeilen), definition_sha256=_sha("\n".join(zeilen)),
                             part_sizes=list(map(len, teile)), reverse_diff_exact=True)


def _pruefe(bedingung: str) -> str:
    # Der vorhandene Wächter fordert den tatsächlichen Zähler 95. Bei
    # Widerspruch wird die laufende Phase mit einem Fehler abgebrochen.
    return f"(95×({bedingung})) Stage01ChunkAssert 0"


def _fx_teile(alias: str, zeilen: list[str]) -> list[str]:
    teile = [zeilen[i:i+12] for i in range(0, len(zeilen), 12)]
    if len(teile[-1]) == 1:
        teile[-1].insert(0, teile[-2].pop())
    namen = [f"{alias}Part{i:02d}" for i in range(len(teile))]
    setup = [v + "←" + nested_fx_expression(t) for v, t in zip(namen, teile)]
    return setup + [alias + "Def←" + ",".join(namen),
                    _pruefe(f"(,{len(zeilen)})≡⍴{alias}Def"),
                    f"{alias}Name←⎕FX {alias}Def",
                    _pruefe(f"'{alias}'≡{alias}Name")]


def _jahresvergleich(funktionen: dict) -> list[str]:
    """Je Aufruf nur die Form des Zählarguments variieren. Beide Auswahlen belegen."""
    setup = []
    for name, alias, anfang, ende, stelle in (
            ("Year5000", "QAS01Jahr", 532, 566, 563),
            ("NextYear", "QAS01Weiter", 586, 606, 603),
            ("PreviousYear", "QAS01Zurueck", 608, 628, 625)):
        block = funktionen[name]
        if (block["path"], block["start_line"], block["end_line"]) != (
                "src/normative_oracle.apl", anfang, ende):
            raise ValueError("QUELLANKER_JAHRESVERGLEICH")
        original = fx_definition_lines(block)
        rang = "  rank←stream ChooseRank 1↑⍴candidates"
        wahl = "  chosen←candidates[rank;]" if stelle == 563 else "  chosen←candidates[rank;1]"
        if (len(original) != ende - anfang or any("QAS01" in z for z in original)
                or original[stelle-anfang:stelle-anfang+2] != [rang, wahl]):
            raise ValueError("ANKER_RANGWAHL")
        # Jeder Wert erhält seinen Rang, die Achsenlängen und die flachen Daten.
        # Die Vorzeichen der Auswahl getrennt belegen, um negative Gate-Tage
        # ohne zeichensatzabhängige Darstellung zu übertragen.
        rangprobe = [
            rang.replace("rank←", "QAS01Alt←", 1),
            rang.replace("1↑", "↑", 1),
            f"  QAS01Formen←QAS01Formen,{stelle}",
            *(f"  QAS01Formen←QAS01Formen,(≢⍴{v}),(⍴{v}),(,{v})"
              for v in ("(1↑⍴candidates)", "(↑⍴candidates)", "QAS01Alt", "rank")),
            "  :If ~(,QAS01Alt)≡,rank ⋄ ⎕ERROR 'QA Rang' ⋄ :EndIf",
        ]
        wahlprobe = [
            wahl.replace("chosen←", "QAS01Wahl←", 1).replace("[rank;", "[QAS01Alt;", 1),
            wahl,
            *(f"  QAS01Formen←QAS01Formen,(≢⍴{v}),(⍴{v}),(0>,{v}),(|,{v})"
              for v in ("QAS01Wahl", "chosen")),
            "  :If ~(,QAS01Wahl)≡,chosen ⋄ ⎕ERROR 'QA Auswahl' ⋄ :EndIf",
        ]
        zeilen = [original[0].replace(name, alias, 1)]
        for nr, z in enumerate(original[1:], anfang+1):
            if z.strip() and not z.lstrip().startswith(("⍝", ":End")):
                zeilen.append(f"  QAS01Ort←{nr}")
            zeilen.extend({stelle: rangprobe, stelle+1: wahlprobe}.get(nr, [z]))
        rueck = [z for z in zeilen if not z.startswith("  QAS01Ort←")]
        rueck[0] = rueck[0].replace(alias, name, 1)
        pos = stelle-anfang
        if rueck[pos:pos+len(rangprobe)+len(wahlprobe)] != rangprobe + wahlprobe:
            raise ValueError("REIHENFOLGE_RANGWAHL")
        rueck[pos:pos+len(rangprobe)+len(wahlprobe)] = [rang, wahl]
        if rueck != original:
            raise ValueError("RUECKVERGLEICH_RANGWAHL")
        setup.extend(_fx_teile(alias, zeilen))
    return setup


def _innen(funktionen: dict) -> list[str]:
    """Beide Kopien behalten die Quellformeln. Pro Messpunkt nur Rang und Achsenlängen."""
    messungen = {
        517: ("n",), 518: ("p",), 520: ("q",), 541: ("a",), 552: ("a", "b"),
        560: ("candidates",), 563: ("stream", "(1↑⍴candidates)"),
        564: ("rank",), 565: ("chosen",),
    }
    setup = []
    for name, alias, anfang, ende in (("SortYear5000", "QAS01Sort", 513, 530),
                                      ("Year5000", "QAS01Jahr", 532, 566)):
        block = funktionen[name]
        if (block["path"], block["start_line"], block["end_line"]) != (
                "src/normative_oracle.apl", anfang, ende):
            raise ValueError("INNERER_QUELLANKER")
        original = fx_definition_lines(block)
        if len(original) != ende - anfang or any("QAS01" in z for z in original):
            raise ValueError("INNERE_QUELLE")
        zeilen = [original[0].replace(name, alias, 1)]
        for nr, z in enumerate(original[1:], anfang + 1):
            if z.strip() and not z.lstrip().startswith(("⍝", ":End")):
                zeilen.append(f"  QAS01Ort←{nr}")
            if nr in messungen:
                formen = "".join(f",(≢⍴{v}),(⍴{v})" for v in messungen[nr])
                eintrag = f"  QAS01Formen←QAS01Formen,{nr}" + formen
                if nr in (518, 520, 541, 552):
                    zeilen.extend((f"  :If ~{nr}∊QAS01Formen", eintrag, "  :EndIf"))
                else:
                    zeilen.append(eintrag)
            if nr == 560:
                if z != "  candidates←SortYear5000 candidates":
                    raise ValueError("SORTIERANKER")
                z = "  candidates←QAS01Sort candidates"
            zeilen.append(z)
        rueck = [zeilen[0].replace(alias, name, 1)]
        for z in zeilen[1:]:
            if z.startswith(("  QAS01Ort←", "  QAS01Formen←")):
                continue
            if z.startswith("  :If ~") and z.endswith("∊QAS01Formen"):
                continue
            if z == "  :EndIf":
                continue
            rueck.append(z.replace("QAS01Sort candidates", "SortYear5000 candidates", 1))
        if rueck != original:
            raise ValueError("INNERE_RUECKREKONSTRUKTION")
        setup.extend(_fx_teile(alias, zeilen))
    return setup


def _teiltest(key: str, info: dict, teile: list[str], pfade: dict) -> list[str]:
    alias = info["alias"]
    stamm = alias.removesuffix("Main")
    ec = alias.removesuffix("TraceMain") + "DiagEC"
    wert = f"(⊃{ec}[⎕IO+2])"
    p = lambda feld: pfade[key + "_" + feld]
    if key == "oracle":
        start = ["QAS01Form←⍬"]
        befund = base._write_expr("(≢⍴QAS01Form),(⍴QAS01Form),QAS01Form", p("form"))
    else:
        start = ["QAS01Ort←0", "QAS01Formen←⍬"]
        befund = base._write_expr("QAS01Ort,QAS01Formen", p("ort"))
    return [
        *INIT,
        f"QAS01TraceTie←(⎕UCS {_codes(p('trace'))}) ⎕NCREATE 0",
        f"(⎕UCS {_codes(info['trace_header'])}) ⎕NAPPEND QAS01TraceTie",
        *teile,
        base._write_expr("⍴"+stamm+"Def", p("def_count")),
        _pruefe(f"(,{info['definition_lines']})≡⍴{stamm}Def"),
        f"{stamm}Name←⎕FX {stamm}Def",
        base._write_expr(stamm+"Name", p("fx")),
        _pruefe(f"'{alias}'≡{stamm}Name"),
        *start,
        "QAS01TraceOK←1",
        f"{ec}←⎕EC '{alias}'",
        _pruefe(f"(,3)≡⍴{ec}"),
        base._write_expr(f"⊃{ec}[⎕IO]", p("ec")),
        base._write_expr(f"⊃{ec}[⎕IO+1]", p("et")),
        base._write_expr(f"(≢⍴{wert}),(⎕DR {wert}),(≢,{wert}),⍴{wert}", p("structure")),
        base._write_payload_expr("⍕"+wert, p("payload")),
        base._write_expr(f"(≢,⍕{wert}),⎕UCS ,⍕{wert}", p("format_ucs")),
        base._write_payload_expr("⍕"+ec, p("full")),
        base._write_expr(f"(≢,⍕{ec}),⎕UCS ,⍕{ec}", p("full_format_ucs")),
        _pruefe("1≡QAS01TraceOK"),
        befund,
    ]


def _ladeprogramme(kandidat: bytes, meta: dict) -> tuple[list[str], int, str, str, list[str]]:
    zeilen = kandidat.decode("cp1252").splitlines(keepends=True)
    treffer = [(i, m) for i, z in enumerate(zeilen)
               if len(z) > 500000 and (m := re.fullmatch(r"(:\d+)=V C (\d+) 1 (\d+) '(.*)'(\r?\n)?", z))]
    if len(treffer) != 1:
        raise ValueError("LX_NICHT_EINDEUTIG")
    i, m = treffer[0]
    lx = m[4].replace("{quad}", "⎕").replace("{diamond}", "⋄")
    if len(lx) != int(m[2]) or m[2] != m[3] or _sha(lx) != meta["outer_lx_sha256"]:
        raise ValueError("LX_UNGUELTIG")
    teile = lx.split(SEP)
    if len(teile) != 28 or not all(t.startswith(PREFIX) for t in teile):
        raise ValueError("LX_AUFBAU")
    programme = [_decode_codes(t[len(PREFIX):]) for t in teile[:23]]
    if (not _decode_codes(teile[23][len(PREFIX):]).startswith(SETUP_PREFIX)
            or [_sha(t) for t in programme] != meta["chunk_inner_sha256"]
            or any(len(t) > 65000 for t in programme)
            or sum(t.count(" Stage01PrefixFix ") for t in programme) != 95):
        raise ValueError("LADEPROGRAMME_ABWEICHEND")
    return zeilen, i, m[1], m[5] or "", teile[:23]


def build_candidate(raw_workspace: bytes, root: pathlib.Path, marker: str,
                    qa_commit: str, jahr: bool = False) -> tuple[bytes, dict]:
    if not re.fullmatch(r"[0-9a-f]{40}", qa_commit):
        raise ValueError("QA_COMMIT_UNGUELTIG")
    vorlage, meta = base.build_stage01_ownership_line39_candidate(raw_workspace, root, marker, qa_commit)
    zeilen, i, gid, ende, lader = _ladeprogramme(vorlage, meta)
    quelle = load_locked_sources(root)
    funktionen = {b["name"]: b for b in quelle["blocks"]}
    if (meta["source_commit"] != SOURCE_COMMIT or len(funktionen) != 95
            or list(funktionen) != meta["function_names"] or meta["chunk_count"] != 23
            or meta["source_manifest_sha256"] != quelle["manifest"]["manifest_sha256"]):
        raise ValueError("QUELLSPERRE")
    schema = JAHR_SCHEMA if jahr else SCHEMA
    auswahl = TESTS[1:] if jahr else TESTS
    kopf = f"{schema}|SOURCE={SOURCE_COMMIT}|QA={qa_commit}|"
    ziel = pathlib.PureWindowsPath(marker)
    felder = ("trace", "fx", "def_count", "ec", "et", "structure", "payload", "format_ucs",
              "full", "full_format_ucs")
    namen = ["load_count", "load_gate", "setup_ec", "done", "trace_helper_fx", "oracle_form", "year_ort"]
    if jahr:
        namen.remove("oracle_form")
    namen.extend(spec[0]+"_"+feld for spec in auswahl for feld in felder)
    pfade = {k: str(ziel.with_name(ziel.stem + "_" + k + ".txt")) for k in namen}
    # Ein Fehler beim Schreiben der Spur darf nicht wie ein Testfehler zum
    # nächsten Alias führen. Der ursprüngliche Schreibbefehl bleibt erhalten.
    helfer = [base.TRACE_HELPER[0], "  QAS01TraceOK←0", *base.TRACE_HELPER[1:], "  QAS01TraceOK←1"]
    setup = [
        "95 Stage01ChunkAssert 0",
        base._write_expr("Stage01PrefixCount", pfade["load_count"]),
        base._marker_write(kopf+"FX=95|", pfade["load_gate"]),
        "QAS01TraceHelperName←⎕FX " + nested_fx_expression(helfer),
        base._write_expr("QAS01TraceHelperName", pfade["trace_helper_fx"]),
        _pruefe("'QAS01T'≡QAS01TraceHelperName"),
        *(_jahresvergleich(funktionen) if jahr else _innen(funktionen)),
    ]
    tests = {}
    for spec in auswahl:
        key, name = spec[:2]
        teile, tests[key] = _definition(funktionen[name], spec, kopf, jahr)
        setup.extend(_teiltest(key, tests[key], teile, pfade))
    programm = SEP.join(setup)
    if "Ownership" in programm or "RunStage01" in programm or base.STAGE01_MARKER in programm:
        raise ValueError("FREMDER_AUFRUF")
    # Nur der endgueltige Transport wird ausgegeben. Das Summenfeld enthält
    # die vollständige letzte EC-Antwort. Die Endmarke belegt nur die Erfassung.
    schluss = SEP.join((
        _pruefe("1≡QAS01SetupPhaseOK"),
        base._write_payload_expr("⍕QAS01OwnershipSetupEC", pfade["setup_ec"]),
        base._marker_write(kopf+"ERFASST|", pfade["done"]),
    ))
    lx = SEP.join([*lader, PREFIX+_codes(SETUP_PREFIX+_codes(programm)), PREFIX+_codes(schluss)])
    gespeichert = lx.replace("⎕", "{quad}").replace("⋄", "{diamond}")
    if not gespeichert.isascii() or "'" in gespeichert or '"' in gespeichert:
        raise ValueError("LX_KODIERUNG")
    zeilen[i] = f"{gid}=V C {len(lx)} 1 {len(lx)} '{gespeichert}'{ende}"
    belege = {k: meta[k] for k in (
        "source_commit", "qa_commit", "source_file_count", "source_manifest_sha256",
        "workspace_source_sha256", "function_count", "unique_function_count", "function_names",
        "chunk_count", "chunk_boundaries", "chunk_inner_sha256", "original_suite_invoked",
        "a_b_probes_reexecuted", "helper_diagnostics_reexecuted", "final_113_byte_marker_generated",
        "per_chunk_checkpoint_receipts_generated",
    )}
    if jahr:
        belege["jahr"] = True
    belege.update(schema=schema, status="GENERATED_NOT_NATIVE_VALIDATED", stage01="NOT_ACCEPTED",
                  native_executed=False, ownership_invoked=False, tests=tests, evidence_paths=pfade,
                  load_gate_token=kopf+"FX=95|", done_token=kopf+"ERFASST|",
                  setup_program_sha256=_sha(programm))
    roh, transport = split_setup_transport("".join(zeilen).encode("cp1252"), belege)
    belege.update(transport)
    alle = belege["evidence_paths"]
    if len(alle) != (16 if jahr else 27) + 9 * len(belege["setup_transport_phases"]) or len(alle) != len({
            pathlib.PureWindowsPath(v) for v in alle.values()}):
        raise ValueError("BELEGPFADE")
    return roh, belege


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo-root", "source", "candidate", "receipt"):
        parser.add_argument("--"+name, type=pathlib.Path, required=True)
    parser.add_argument("--marker", required=True)
    parser.add_argument("--qa-commit", required=True)
    parser.add_argument("--jahr", action="store_true", help="Nur Jahresauswahl und Rangformen prüfen")
    args = parser.parse_args()
    try:
        kandidat, belege = build_candidate(args.source.read_bytes(), args.repo_root.resolve(),
                                           args.marker, args.qa_commit, args.jahr)
        args.candidate.write_bytes(kandidat)
        code = 0
    except Exception as exc:
        belege = dict(schema=JAHR_SCHEMA if args.jahr else SCHEMA, status="GENERATION_FAILED", stage01="NOT_ACCEPTED",
                      native_executed=False, source_commit=SOURCE_COMMIT, qa_commit=args.qa_commit,
                      error=f"{type(exc).__name__}: {exc}")
        if args.jahr:
            belege["jahr"] = True
        print(belege["error"], file=sys.stderr)
        code = 2
    args.receipt.write_bytes((json.dumps(belege, indent=2, ensure_ascii=False)+"\n").encode())
    return code


if __name__ == "__main__":
    raise SystemExit(main())
