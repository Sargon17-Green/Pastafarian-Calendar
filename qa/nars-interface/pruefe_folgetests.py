#!/usr/bin/env python3
"""Unabhängige statische und native Belegprüfung für zwei isolierte Stufe-1-Diagnosen."""
import argparse
import hashlib
import json
import math
import pathlib
import re
import sys

from stage01_authorized_source import load_locked_sources

QUELLE = "b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
SCHEMA = "APL_GERMAN_STAGE01_FOLGETESTS_V1"
JAHR_SCHEMA = "APL_GERMAN_STAGE01_JAHR_V1"
TESTS = {"oracle": ("RunStage01OracleStateTests", "R", 36, 117),
         "year": ("RunStage01YearTests", "Y", 21, 66)}
TRENNER = " ⋄ "
BELEGE = "ec et payload full structure format_ucs full_format_ucs".split()


def fordere(bedingung, meldung):
    if not bedingung:
        raise ValueError(meldung)


def sha(wert):
    return hashlib.sha256(wert if isinstance(wert, bytes) else wert.encode()).hexdigest()


def ucs(text):
    return "(⎕UCS " + " ".join(map(str, map(ord, text))) + ")" if text else "(0⍴⎕UCS 32)"


def vektor(zeilen):
    fordere(len(zeilen) >= 2, "Einzelzeile ohne Kapselung")
    return "(" + " ".join(map(ucs, zeilen)) + ")"


def auspacken(ausdruck, anfang):
    fordere(ausdruck.startswith(anfang), "Falscher Aufruf im Transport")
    zahlen = ausdruck[len(anfang):]
    text = "".join(chr(int(x)) for x in zahlen.split())
    fordere(ucs(text) == "(⎕UCS " + zahlen + ")", "Nicht umkehrbare Unicode-Kodierung")
    return text


def programme(raw, k, sperre):
    zeilen = raw.decode("cp1252").splitlines()
    [nummer] = [m[1] for z in zeilen if (m := re.fullmatch(r"\s*\d+\s*=\s*\{quad\}lx\s*=\s*:(\d+)\s*", z, re.I))]
    [lx] = [z for z in zeilen if z.startswith(":" + nummer + "=")]
    m = re.fullmatch(r":\d+=V C (\d+) 1 (\d+) '([^']+)'", lx)
    fordere(m is not None, "Ungültiges LX-Format")
    aussen = m[3].replace("{quad}", "⎕").replace("{diamond}", "⋄")
    fordere(len(aussen) == int(m[1]) == int(m[2]) == k["outer_lx_chars"]
            and sha(aussen) == k["outer_lx_sha256"], "LX-Länge oder SHA256")
    teile = [auspacken(x, "⎕EC ⎕UCS ") for x in aussen.split(TRENNER)]
    fordere(all(0 < len(x) <= 65000 for x in teile), "Transportlänge")
    grenzen = [*range(5, 91, 5), *range(91, 96)]
    fordere(k["chunk_boundaries"] == grenzen and k["chunk_count"] == 23
            and k["chunk_inner_sha256"] == list(map(sha, teile[:23])), "Ladegrenzen oder Hashwerte")
    # Unabhängig vom Kandidaten die ersten drei Anweisungen des belegten 95er-Imports sperren.
    hilfen = TRENNER.join(teile[0].split(TRENNER)[:3])
    fordere(sha(hilfen) == "77ca5767e5630d29e740316fc392c79d9b7856e60648379590270278bc76cd3b",
            "Geänderte Ladehilfe")
    start = 0
    for i, ende in enumerate(grenzen):
        soll = [hilfen] if not i else []
        for block in sperre["blocks"][start:ende]:
            zeilen = block["lines"]
            fx = vektor([zeilen[0][1:].strip(), *zeilen[1:-1]])
            soll.append(ucs(block["name"]) + " Stage01PrefixFix " + fx)
        fordere(teile[i] == TRENNER.join(soll), f"Ladeprogramm {i+1} weicht von der Quelle ab")
        start = ende
    return teile[23:]


def aliasdaten(name, block, kopf, jahr=False):
    original, buchstabe, anzahl, laenge = TESTS[name]
    alias = "QAS01" + name.title() + "TraceMain"
    zeilen = block["lines"]
    soll = [zeilen[0][1:].strip().replace(original, alias, 1)]
    marken, karte = [], []
    for nr, zeile in enumerate(zeilen[1:-1], block["start_line"] + 1):
        if not zeile.strip():
            soll.append(zeile)
            continue
        i = len(karte) + 1
        s, e = (f"{buchstabe}{i:03d}{ende}" for ende in "SE")
        marken.extend([s, e])
        karte.append(dict(ordinal=i, source_line=nr, statement=zeile.strip(), start_token=s, end_token=e))
        soll.append(f"  QAS01T '{s}'")
        if nr == 130:
            fordere(s == "R027S" and zeile.count("(⊂2=⍴sauceB)") == 1, "Quellanker für die Sauce-Form")
            soll.append("  QAS01Form←⍴sauceB")
            zeile = zeile.replace("(⊂2=⍴sauceB)", "(⊂(,2)≡⍴sauceB)")
        elif nr == 147:
            fordere(s == "Y002S" and zeile == "  anchor←Year5000 FOUNDATION_DAY", "Quellanker für das Ankerjahr")
            zeile = "  anchor←QAS01Jahr FOUNDATION_DAY"
        elif jahr and nr in (153, 156, 162):
            alt, neu = {153: ("Year5000", "QAS01Jahr"), 156: ("NextYear", "QAS01Weiter"),
                        162: ("PreviousYear", "QAS01Zurueck")}[nr]
            fordere(zeile.count(alt) == 1, f"Jahresaufruf in Zeile {nr}")
            zeile = zeile.replace(alt, neu, 1)
        soll.extend([zeile, f"  QAS01T '{e}'"])
    fordere(len(karte) == anzahl and len(soll) == laenge, f"{name} Quellumfang")
    teile = [soll[i:i+12] for i in range(0, len(soll), 12)]
    daten = dict(name=original, alias=alias, trace_header=kopf + "ALIAS=" + alias + "|",
                 tokens=marken, source_map=karte, statement_count=anzahl, definition_lines=laenge,
                 definition_sha256=sha("\n".join(soll)), part_sizes=list(map(len, teile)), reverse_diff_exact=True)
    return daten, teile


def schreibe(ausdruck, pfad):
    return ausdruck + " ⎕NAPPEND (" + ucs(pfad) + " ⎕NCREATE 0)"


def formatiere(ausdruck, pfad):
    return schreibe("(⍕(" + ausdruck + "))", pfad)


def ec_programm(ec, pfad):
    wert = f"(⊃{ec}[⎕IO+2])"
    def text(k, ausdruck):
        return formatiere(ausdruck, pfad(k))
    def huelle(k, x):
        return text(k, f"8000001 , (⍴(⍕{x})) , 8000002 , (⎕UCS , (⍕{x}))")
    return [text("ec", f"⊃{ec}[⎕IO]"), text("et", f"⊃{ec}[⎕IO+1]"),
            huelle("payload", wert), huelle("full", ec),
            text("structure", f"(≢⍴{wert}),(⎕DR {wert}),(≢,{wert}),⍴{wert}"),
            text("format_ucs", f"(≢,⍕{wert}),⎕UCS ,⍕{wert}"),
            text("full_format_ucs", f"(≢,⍕{ec}),⎕UCS ,⍕{ec}")]


def transport(p, k, setup):
    fordere(p[0] == "QAS01SetupPhaseOK←1", "Startzustand der Phasen")
    phasen = k["setup_transport_phases"]
    ausgabe = []
    for i, meta in enumerate(phasen, 1):
        schluessel, ec = f"setup_phase_{i:02d}", f"QAS01SetupPhaseEC{i:02d}"
        gruppe = p[1+12*(i-1):1+12*i]
        aufruf = gruppe[2]
        inhalt = auspacken(aufruf, ec + "←⎕EC (QAS01SetupPhaseWasOK)/⎕UCS ")
        ausgabe.append(inhalt)
        fordere(0 < len(inhalt) <= 16000 and meta == dict(index=i, chars=len(inhalt), sha256=sha(inhalt),
                statement_count=len(inhalt.split(TRENNER)), capture_chars=len(aufruf), expression=inhalt,
                receipt_prefix=schluessel), f"Phase {i} Inhalt oder Grenze")
        def pfad(feld):
            return k["evidence_paths"][schluessel + "_" + feld]
        rc, et, wert = [f"(⊃{ec}[⎕IO{offset}])" for offset in ("", "+1", "+2")]
        regel = f"QAS01SetupPhaseOK←(1≡QAS01SetupPhaseWasOK)∧((,3)≡⍴{ec})∧(0 0≡{et})∧"
        normal = f"((1≡{rc})∨(2≡{rc}))"
        regel += (f"{normal}∧(95≡{wert})" if i == 1 else
                  f"(({normal}∧0<≢,{wert})∨((3≡{rc})∧(0 0⍴0)≡{wert}))")
        belege = ec_programm(ec, pfad)
        fordere(gruppe == [formatiere("QAS01SetupPhaseOK", pfad("pre")),
                "QAS01SetupPhaseWasOK←QAS01SetupPhaseOK ⋄ QAS01SetupPhaseOK←0", aufruf,
                *belege[:4], regel, formatiere("QAS01SetupPhaseOK", pfad("post")), *belege[4:]],
                f"Phase {i} Prüfbedingung oder Belegpfad")
    gesamter_text = TRENNER.join(ausgabe)
    fordere(len(phasen) >= 4 and ausgabe[:3] == setup[:3] and gesamter_text == TRENNER.join(setup)
            and sha(gesamter_text) == k["setup_program_sha256"] == k["setup_transport_original_sha256"]
            and k["setup_transport_original_statement_count"] == len(setup)
            and k["setup_transport_reverse_diff_exact"] is True, "Rückvergleich des Aufbaus")
    return p[1+12*len(phasen):]


def pruefaufruf(formel):
    return f"(95×({formel})) Stage01ChunkAssert 0"


def rangzeilen(nr, zeile):
    if nr in (563, 603, 625):
        fordere(zeile == "  rank←stream ChooseRank 1↑⍴candidates", "Quellanker Rang")
        return ["  QAS01Alt←stream ChooseRank 1↑⍴candidates", "  rank←stream ChooseRank ↑⍴candidates",
                f"  QAS01Formen←QAS01Formen,{nr}",
                *(f"  QAS01Formen←QAS01Formen,(≢⍴{v}),(⍴{v}),(,{v})"
                  for v in ("(1↑⍴candidates)", "(↑⍴candidates)", "QAS01Alt", "rank")),
                "  :If ~(,QAS01Alt)≡,rank ⋄ ⎕ERROR 'QA Rang' ⋄ :EndIf"]
    if nr in (564, 604, 626):
        index = "" if nr == 564 else "1"
        fordere(zeile == f"  chosen←candidates[rank;{index}]", "Quellanker Auswahl")
        return [f"  QAS01Wahl←candidates[QAS01Alt;{index}]", zeile,
                *(f"  QAS01Formen←QAS01Formen,(≢⍴{v}),(⍴{v}),(0>,{v}),(|,{v})"
                  for v in ("QAS01Wahl", "chosen")),
                "  :If ~(,QAS01Wahl)≡,chosen ⋄ ⎕ERROR 'QA Auswahl' ⋄ :EndIf"]
    return [zeile]


def jahreskopien(funktionen, jahr=False):
    """Erwartete innere Definitionen direkt aus den gesperrten Quellzeilen aufbauen."""
    variablen = {517: ("n",), 518: ("p",), 520: ("q",), 541: ("a",), 552: ("a", "b"),
                 560: ("candidates",), 563: ("stream", "(1↑⍴candidates)"), 564: ("rank",), 565: ("chosen",)}
    aufbau = []
    anker = ("Year5000", "QAS01Jahr", 532, 566)
    kopien = ((anker, ("NextYear", "QAS01Weiter", 586, 606), ("PreviousYear", "QAS01Zurueck", 608, 628))
              if jahr else (("SortYear5000", "QAS01Sort", 513, 530), anker))
    for original, alias, anfang, ende in kopien:
        block = funktionen[original]
        fordere((block["path"], block["start_line"], block["end_line"]) ==
                ("src/normative_oracle.apl", anfang, ende), "Quellgrenzen der Jahresfunktion")
        zeilen = block["lines"]
        fx = [zeilen[0][1:].strip().replace(original, alias, 1)]
        for nr, zeile in enumerate(zeilen[1:-1], anfang+1):
            if zeile.strip() and not zeile.lstrip().startswith(("⍝", ":End")):
                fx.append(f"  QAS01Ort←{nr}")
            if jahr:
                fx.extend(rangzeilen(nr, zeile))
                continue
            if nr in variablen:
                formen = "".join(f",(≢⍴{v}),(⍴{v})" for v in variablen[nr])
                protokoll = f"  QAS01Formen←QAS01Formen,{nr}" + formen
                if nr in (518, 520, 541, 552):
                    fx.extend([f"  :If ~{nr}∊QAS01Formen", protokoll, "  :EndIf"])
                else:
                    fx.append(protokoll)
            if nr == 560:
                fordere(zeile == "  candidates←SortYear5000 candidates", "Sortieraufruf")
                zeile = "  candidates←QAS01Sort candidates"
            fx.append(zeile)
        teile = []
        start = 0
        while start < len(fx):
            schritt = 11 if len(fx)-start == 13 else 12
            teil = alias+f"Part{len(teile):02d}"
            teile.append(teil)
            aufbau.append(teil+"←"+vektor(fx[start:start+schritt]))
            start += schritt
        aufbau.extend([alias+"Def←"+",".join(teile), pruefaufruf(f"(,{len(fx)})≡⍴{alias}Def"),
                       f"{alias}Name←⎕FX {alias}Def", pruefaufruf(f"'{alias}'≡{alias}Name")])
    return aufbau


def statische_pruefung(k, raw, qa, jahr=False):
    sperre = load_locked_sources(pathlib.Path.cwd())
    manifest = sperre["manifest"]
    schema = JAHR_SCHEMA if jahr else SCHEMA
    tests = {"year": TESTS["year"]} if jahr else TESTS
    fordere(k.get("jahr", False) is jahr, "Unpassender Jahresmodus")
    fordere(re.fullmatch("[a-f0-9]{40}", qa) and k["schema"] == schema
            and k["source_commit"] == manifest["source_commit"] == QUELLE and k["qa_commit"] == qa
            and k["source_manifest_sha256"] == manifest["manifest_sha256"] and k["source_file_count"] == 5
            and k["function_names"] == manifest["ordered_function_names"]
            and k["function_count"] == k["unique_function_count"] == 95, "Quell- oder QA-Sperre")
    fordere(k["candidate_bytes"] == len(raw) and k["candidate_sha256"] == sha(raw), "Kandidatenbindung")
    fordere(k["stage01"] == "NOT_ACCEPTED" and k["status"] == "GENERATED_NOT_NATIVE_VALIDATED"
            and k["per_chunk_checkpoint_receipts_generated"] == 0 and all(k[f] is False for f in
            ("native_executed", "original_suite_invoked", "ownership_invoked", "a_b_probes_reexecuted",
             "helper_diagnostics_reexecuted", "final_113_byte_marker_generated")), "Diagnoseumfang")
    kopf = f"{schema}|SOURCE={QUELLE}|QA={qa}|"
    fordere(k["load_gate_token"] == kopf+"FX=95|" and k["done_token"] == kopf+"ERFASST|", "Kopfbindung")
    p = programme(raw, k, sperre)
    n = len(k["setup_transport_phases"])
    pfade = k["evidence_paths"]
    schluessel = ["load_count", "load_gate", "trace_helper_fx", "setup_ec", "done", "year_ort"]
    if not jahr:
        schluessel.append("oracle_form")
    schluessel += [t+"_"+f for t in tests for f in ["trace", "fx", "def_count", *BELEGE]]
    schluessel += [f"setup_phase_{i:02d}_{f}" for i in range(1, n+1) for f in ["pre", "post", *BELEGE]]
    basis = pfade["done"].removesuffix("_done.txt")
    fordere(pfade == {f: basis+("_setup_ec_" if f.startswith("setup_phase_") else "_")+f+".txt"
                      for f in schluessel} and len(set(map(pathlib.PureWindowsPath, pfade.values()))) == (16 if jahr else 27)+9*n,
            "Pfadvertrag")
    helfer = ["QAS01T token;unused", "  QAS01TraceOK←0", "  unused←token ⎕NAPPEND QAS01TraceTie",
              "  QAS01TraceOK←1"]
    setup = ["95 Stage01ChunkAssert 0", formatiere("Stage01PrefixCount", pfade["load_count"]),
             schreibe(ucs(k["load_gate_token"]), pfade["load_gate"]),
             "QAS01TraceHelperName←⎕FX " + vektor(helfer),
             formatiere("QAS01TraceHelperName", pfade["trace_helper_fx"]),
             pruefaufruf("'QAS01T'≡QAS01TraceHelperName")]
    fordere(k["tests"].keys() == tests.keys(), "Umfang der Teiltests")
    setup.extend(jahreskopien({b["name"]: b for b in sperre["blocks"]}, jahr))
    for name, (original, _, _, laenge) in tests.items():
        [block] = [x for x in sperre["blocks"] if x["name"] == original]
        daten, teile = aliasdaten(name, block, kopf, jahr)
        fordere(k["tests"][name] == daten, f"{name} Quellzuordnung oder Marken")
        stamm = "QAS01" + name.title() + "Trace"
        ec = "QAS01" + name.title() + "DiagEC"
        variablen = [f"{stamm}Part{i:02d}" for i in range(len(teile))]
        def pfad(f):
            return pfade[name+"_"+f]
        belege = ec_programm(ec, pfad)
        if name == "oracle":
            start = ["QAS01Form←⍬"]
            zusatz = formatiere("(≢⍴QAS01Form),(⍴QAS01Form),QAS01Form", pfad("form"))
        else:
            start = ["QAS01Ort←0", "QAS01Formen←⍬"]
            zusatz = formatiere("QAS01Ort,QAS01Formen", pfad("ort"))
        setup.extend([*manifest["test_initializers"], "QAS01TraceTie←"+ucs(pfad("trace"))+" ⎕NCREATE 0",
                      ucs(daten["trace_header"])+" ⎕NAPPEND QAS01TraceTie",
                      *(v+"←"+vektor(t) for v, t in zip(variablen, teile)),
                      stamm+"Def←"+",".join(variablen), formatiere("⍴"+stamm+"Def", pfad("def_count")),
                      pruefaufruf(f"(,{laenge})≡⍴{stamm}Def"), f"{stamm}Name←⎕FX {stamm}Def",
                      formatiere(stamm+"Name", pfad("fx")), pruefaufruf(f"'{stamm}Main'≡{stamm}Name"),
                      *start, "QAS01TraceOK←1", f"{ec}←⎕EC '{stamm}Main'", pruefaufruf(f"(,3)≡⍴{ec}"),
                      *(belege[i] for i in (0, 1, 4, 2, 5, 3, 6)), pruefaufruf("1≡QAS01TraceOK"), zusatz])
    schluss = transport(p, k, setup)
    gesamt = "8000001 , (⍴(⍕QAS01OwnershipSetupEC)) , 8000002 , (⎕UCS , (⍕QAS01OwnershipSetupEC))"
    fordere(schluss == [f"QAS01OwnershipSetupEC←QAS01SetupPhaseEC{n:02d}",
                        TRENNER.join([pruefaufruf("1≡QAS01SetupPhaseOK"), formatiere(gesamt, pfade["setup_ec"]),
                                      schreibe(ucs(k["done_token"]), pfade["done"])])], "Abschlussprogramm")


def huelle(text, zeuge):
    start, *v = map(int, text.split())
    fordere(start == 8000001 and 8000001 not in v and v.count(8000002) == 1, "Hüllenmarken")
    j = v.index(8000002)
    form, codes = v[:j], v[j+1:]
    fordere(all(n >= 0 for n in form) and math.prod(form) == len(codes)
            and all(0 <= n <= 0x10ffff and not 0xd800 <= n <= 0xdfff for n in codes)
            and list(map(int, zeuge.split())) == [len(codes), *codes], "Hüllenform oder Unicode-Zeuge")
    return "".join(map(chr, codes))


def rueckgabe(lese, prefix, daten, phase=None):
    def feld(f):
        return lese(prefix+"_"+f)
    daten["ec"] = int(feld("ec"))
    daten["et"] = list(map(int, feld("et").split()))
    rang, dr, zahl, *form = map(int, feld("structure").split())
    daten.update(rang=rang, dr=dr, anzahl=zahl, form=form)
    fordere(rang == len(form) and dr >= 0 and all(n >= 0 for n in form) and zahl == math.prod(form),
            "Widersprüchliche Struktur")
    wert = huelle(feld("payload"), feld("format_ucs"))
    voll = huelle(feld("full"), feld("full_format_ucs"))
    daten.update(nutzzeichen=len(wert), gesamtzeichen=len(voll))
    if daten["ec"] == 0:
        daten["diagnose"] = wert[:500]
    fordere(voll and daten["et"] == [0, 0], "Leere Gesamtrückgabe oder ET")
    if phase is None or daten["ec"] == 3:
        fordere(phase != 1 and daten["ec"] == 3 and form == [0, 0] and not wert
                and voll.split() == ["3", "0", "0"], "Kein belegter Abschluss mit EC 3 und ET 0 0")
    else:
        fordere(daten["ec"] in (1, 2) and zahl > 0 and wert, "Phasenergebnis fehlt oder fehlerhaft")
        if phase == 1:
            fordere(rang == 0 and zahl == 1 and wert.strip() == "95", "Ladezähler ungleich 95")


def spur(lese, name, test, daten):
    inhalt = lese(name+"_trace")
    fordere(inhalt.startswith(test["trace_header"]), "Spurkopf")
    text = inhalt[len(test["trace_header"]):]
    tokens = test["tokens"]
    n = 0
    while n < len(tokens) and text.startswith(tokens[n], n*5):
        n += 1
    daten.update(ereignisse=n, erwartet=len(tokens), abgeschlossen=n//2,
                 naechste_marke=tokens[n] if n < len(tokens) else None,
                 quellzeile=test["source_map"][n//2]["source_line"] if n < len(tokens) else None)
    fordere(text == "".join(tokens), "Unvollständige oder abweichende Spur")


def rangbelege(zahlen, daten):
    """Die erwarteten Formen bestimmen die Feldgrenzen, auch bei beschädigten Rohdaten."""
    fordere(zahlen, "Ort der Jahresdiagnose fehlt")
    belege = daten["rangbelege"] = []
    pos = 1

    def nimm(umfang):
        nonlocal pos
        werte = zahlen[pos:pos+umfang]
        fordere(len(werte) == umfang, f"Unvollständiger Rangbeleg ab Zahl {pos+1}")
        pos += umfang
        return werte

    def feld(form, mit_vorzeichen=False):
        fordere(nimm(1+len(form)) == [len(form), *form], f"Rang oder Form abweichend, erwartet {form}")
        anzahl = math.prod(form)
        if not mit_vorzeichen:
            return nimm(anzahl)
        vorzeichen, betraege = nimm(anzahl), nimm(anzahl)
        fordere(all(v in (0, 1) and (not v or b > 0) for v, b in zip(vorzeichen, betraege)),
                "Ungültiges Vorzeichen der Auswahl")
        return [-b if v else b for v, b in zip(vorzeichen, betraege)]

    for nr in (563, 563, 603, 625):
        fordere(nimm(1) == [nr], f"Fehlende Aufrufgrenze in Zeile {nr}")
        anzahl = feld([1])[0]
        fordere(feld([]) == [anzahl], f"Abweichende Anzahl in Zeile {nr}")
        rang = feld([1])[0]
        fordere(feld([]) == [rang] and 1 <= rang <= anzahl, f"Abweichender Auswahlrang in Zeile {nr}")
        form = [4] if nr == 563 else []
        auswahl = feld([1, *form], True)
        fordere(feld(form, True) == auswahl, f"Abweichende Auswahl in Zeile {nr+1}")
        belege.append(dict(zeile=nr, anzahl=anzahl, rang=rang, auswahl=auswahl))
    fordere(belege[0] == belege[1], "Die beiden Ankerjahresauswahlen weichen voneinander ab")
    fordere(pos == len(zahlen) and zahlen[0] == 627, "Unvollständiger Abschluss der Rangdiagnose")


def zusatzbeleg(lese, name, daten, jahr=False):
    feld = "oracle_form" if name == "oracle" else "year_ort"
    roh = lese(feld)
    zahlen = daten[feld] = list(map(int, roh.replace("¯", "-").split()))
    if name == "oracle":
        fordere(roh == "1 1 2", "Abweichende Form von sauceB")
    elif jahr:
        fordere(all(re.fullmatch(r"[0-9]+", x) for x in roh.split()), "Ungültige Rangdaten")
        rangbelege(zahlen, daten)
    else:
        fordere(zahlen and zahlen[0] == 565 and all(z >= 0 for z in zahlen)
                and all(re.fullmatch(r"[0-9]+", x) for x in roh.split()), "Jahresdiagnose unvollständig")


def pruefe(ordner: pathlib.Path, qa: str, statisch: bool, jahr=False):
    ergebnis = dict(stage01="NOT_ACCEPTED", source_commit=QUELLE, qa_commit=qa, statisch=statisch,
                    fehler=[], tests={}, phasen=[])
    fehler = ergebnis["fehler"]
    def lese(f):
        return (ordner/(f+".txt")).read_bytes().decode("utf-8")
    def pruefpunkt(ziel, name, funktion, *args):
        try:
            funktion(*args)
        except Exception as exc:
            ziel.append(f"{name} – {type(exc).__name__} {exc}")
    def exakt(f, soll):
        fordere(lese(f) == soll, "Inhalt abweichend")
    def laufdaten():
        lauf = json.loads((ordner/"lauf.json").read_bytes())
        fordere(lauf["qa_commit"] == qa and lauf["source_commit"] == QUELLE and lauf["stage01"] == "NOT_ACCEPTED"
                and lauf["vorlage_sha256"] == k["workspace_source_sha256"]
                and lauf["candidate_sha256"] == k["candidate_sha256"] and 0 <= lauf["dauer_ms"] < 120000
                and lauf["fehler"] == [] and all(lauf[f] is True for f in
                ("runtime_verified", "interpreter_executed", "process_terminated", "done_marker_exact"))
                and all(lauf[f] is False for f in
                ("deadline_elapsed", "original_suite_invoked", "final_113_byte_marker_generated")), "Laufvertrag")
    try:
        k = json.loads((ordner/"kandidat.json").read_bytes())
        statische_pruefung(k, (ordner/"candidate.ws.nars").read_bytes(), qa, jahr)
        if jahr:
            ergebnis["jahr"] = True
        ergebnis.update(ladeprogramme=23, funktionen=95, phasenzahl=len(k["setup_transport_phases"]),
                        pfade=len(k["evidence_paths"]), kandidat_sha256=k["candidate_sha256"])
        if statisch:
            return ergebnis
        pruefpunkt(fehler, "Lauf", laufdaten)
        for f, soll in (("load_count", "95"), ("load_gate", k["load_gate_token"]),
                        ("trace_helper_fx", "QAS01T"), ("done", k["done_token"])):
            pruefpunkt(fehler, f, exakt, f, soll)
        for phase in k["setup_transport_phases"]:
            i, prefix = phase["index"], phase["receipt_prefix"]
            daten = {"index": i}
            ergebnis["phasen"].append(daten)
            for f in ("pre", "post"):
                pruefpunkt(fehler, prefix+"_"+f, exakt, prefix+"_"+f, "1")
            pruefpunkt(fehler, prefix, rueckgabe, lese, prefix, daten, i)
        pruefpunkt(fehler, "setup_ec", lambda: exakt("setup_ec", lese(prefix+"_full")))
        for name, test in k["tests"].items():
            teil = []
            daten = ergebnis["tests"][name] = dict(fehler=teil)
            for f, soll in (("fx", test["alias"]), ("def_count", str(test["definition_lines"]))):
                pruefpunkt(teil, f, exakt, name+"_"+f, soll)
            pruefpunkt(teil, "Spur", spur, lese, name, test, daten)
            pruefpunkt(teil, "Rückgabe", rueckgabe, lese, name, daten)
            pruefpunkt(teil, "Zusatzbeleg", zusatzbeleg, lese, name, daten, jahr)
            daten["vollstaendig"] = not teil
            fehler.extend(name+" – "+eintrag for eintrag in teil)
    except Exception as exc:
        fehler.append(f"Prüfung – {type(exc).__name__} {exc}")
    if not statisch:
        (ordner/"ergebnis.json").write_text(json.dumps(ergebnis, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    if fehler:
        raise ValueError(" | ".join(fehler))
    return ergebnis


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ordner", type=pathlib.Path)
    parser.add_argument("qa")
    parser.add_argument("--statisch", action="store_true")
    parser.add_argument("--jahr", action="store_true", help="Nur die vier Rangzeugnisse des Jahrestests prüfen")
    args = parser.parse_args()
    try:
        print(json.dumps(pruefe(args.ordner, args.qa, args.statisch, args.jahr), indent=2, ensure_ascii=False))
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
