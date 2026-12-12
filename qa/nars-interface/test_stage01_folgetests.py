"""Stufe 1 – Quellanker und Negativfälle ohne Aufruf eines Interpreters."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from stage01_folgetests import build_candidate
from pruefe_folgetests import pruefe

ROOT = Path(__file__).resolve().parents[2]
QA = "ac8fc34a73b478cff80aa081f4afb57ede231c21"
VORLAGE = b"[General]\r\nVersion=1\r\n[Globals]\r\n:3=V C 0 1 0 ''\r\n[Vars.0]\r\n5={quad}lx=:3\r\n[Fcns.0]\r\n0=foo=:3\r\n"
MARKER = r"D:\a\_temp\apl_folge\nachweis.txt"


class Folgetests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.meta = build_candidate(VORLAGE, ROOT, MARKER, QA)

    def pruefen(self, m, raw=None, qa=QA, statisch=True):
        with TemporaryDirectory() as temp:
            p = Path(temp)
            (p / "candidate.ws.nars").write_bytes(self.raw if raw is None else raw)
            (p / "kandidat.json").write_text(json.dumps(m), encoding="utf-8")
            return pruefe(p, qa, statisch)

    def test_vollstaendige_gegenpruefung(self):
        self.pruefen(self.meta)
        self.assertEqual(self.meta["stage01"], "NOT_ACCEPTED")
        self.assertEqual(len(self.meta["evidence_paths"]), 27 + 9*len(self.meta["setup_transport_phases"]))
        self.assertEqual(self.meta["chunk_boundaries"], [*range(5, 91, 5), *range(91, 96)])
        self.assertEqual(self.meta["function_count"], 95)

    def test_anker_und_umlauf(self):
        for name, token, umfang, start, ende in (("oracle", "R", 36, 100, 142), ("year", "Y", 21, 146, 168)):
            test = self.meta["tests"][name]
            self.assertEqual(test["tokens"], [f"{token}{n:03d}{x}" for n in range(1, umfang+1) for x in "SE"])
            self.assertTrue(test["reverse_diff_exact"])
            self.assertGreaterEqual(min(test["part_sizes"]), 2)
            self.assertEqual(test["source_map"][0]["source_line"], start)
            self.assertEqual(test["source_map"][-1]["source_line"], ende)
        oracle = self.meta["tests"]["oracle"]["source_map"]
        self.assertEqual([a["source_line"] for a in oracle if a["statement"] == "EnsureGate 1"], [108, 120])
        self.assertEqual([a["source_line"] for a in oracle if "ec←⎕EC" in a["statement"]], [103, 111, 132, 137])

    def test_gezielte_diagnose(self):
        oracle = self.meta["tests"]["oracle"]
        jahr = self.meta["tests"]["year"]
        self.assertEqual((oracle["definition_lines"], jahr["definition_lines"]), (117, 66))
        self.assertIn("(⊂2=⍴sauceB)", oracle["source_map"][26]["statement"])
        self.assertEqual(jahr["source_map"][1]["statement"], "anchor←Year5000 FOUNDATION_DAY")
        setup = " ⋄ ".join(p["expression"] for p in self.meta["setup_transport_phases"])
        self.assertEqual(setup.count("QAS01Form←⍬"), 1)
        self.assertEqual(setup.count("QAS01Ort←0"), 1)
        self.assertLess(setup.index("QAS01Ort←0"), setup.index("⎕EC 'QAS01YearTraceMain'"))
        self.assertLess(setup.index("⎕EC 'QAS01YearTraceMain'"), setup.index("QAS01Ort,QAS01Formen"))
        for name in ("QAS01Form←⍴sauceB", "anchor←QAS01Jahr FOUNDATION_DAY", "QAS01Ort←565"):
            text = "(⎕UCS " + " ".join(map(str,map(ord,"  "+name))) + ")"
            self.assertEqual(setup.count(text), 1, name)

    def test_fremder_stand(self):
        with self.assertRaises(ValueError):
            self.pruefen(self.meta, qa="0"*40)
        for key, wert in (("source_commit", "0"*40), ("function_count", 94), ("original_suite_invoked", True),
                          ("stage01", "ACCEPTED"), ("ownership_invoked", True), ("final_113_byte_marker_generated", True)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.pruefen(dict(self.meta, **{key: wert}))

    def test_kollision_unter_windows(self):
        m = deepcopy(self.meta)
        m["evidence_paths"]["oracle_trace"] = m["evidence_paths"]["year_trace"].upper()
        with self.assertRaises(ValueError):
            self.pruefen(m)

    def test_falsche_spur_oder_quellzeile(self):
        for name in ("oracle", "year"):
            m = deepcopy(self.meta)
            m["tests"][name]["tokens"].pop()
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.pruefen(m)
            m = deepcopy(self.meta)
            m["tests"][name]["source_map"][0]["statement"] = "GateReset 1"
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.pruefen(m)

    def test_geaenderter_transport(self):
        m = deepcopy(self.meta)
        m["setup_transport_phases"][0]["expression"] = "94 Stage01ChunkAssert 0"
        with self.assertRaises(ValueError):
            self.pruefen(m)
        raw = self.raw.replace(b"{quad}EC {quad}UCS 9109", b"{quad}EC {quad}UCS 9110", 1)
        self.assertNotEqual(raw, self.raw)
        with self.assertRaises(ValueError):
            self.pruefen(dict(self.meta, candidate_sha256=hashlib.sha256(raw).hexdigest()), raw=raw)

    def test_synthetische_belege_und_unabhaengige_fehler(self):
        self._simulation(self.raw, self.meta, False)

    def test_jahresauswahl_und_abweichungen(self):
        raw, m = build_candidate(VORLAGE, ROOT, MARKER, QA, jahr=True)
        self.assertEqual(set(m["tests"]), {"year"})
        self.assertEqual(m["schema"], "APL_GERMAN_STAGE01_JAHR_V1")
        self.assertEqual(len(m["evidence_paths"]), 16 + 9*len(m["setup_transport_phases"]))
        self.assertFalse(any(k.startswith("oracle_") for k in m["evidence_paths"]))
        with self.assertRaises(ValueError):
            self.pruefen(m, raw)
        self._simulation(raw, m, True)

    def _simulation(self, raw, m, jahr):
        # Ausschließlich simulierte Belege in einem temporären Verzeichnis.
        with TemporaryDirectory() as temp:
            p = Path(temp)
            (p / "candidate.ws.nars").write_bytes(raw)
            (p / "kandidat.json").write_text(json.dumps(m), encoding="utf-8")
            lauf = dict(source_commit=m["source_commit"], qa_commit=QA, stage01="NOT_ACCEPTED",
                        vorlage_sha256=m["workspace_source_sha256"], candidate_sha256=m["candidate_sha256"],
                        dauer_ms=1, runtime_verified=True, interpreter_executed=True, process_terminated=True,
                        done_marker_exact=True, deadline_elapsed=False, original_suite_invoked=False,
                        final_113_byte_marker_generated=False, fehler=[])
            (p / "lauf.json").write_text(json.dumps(lauf), encoding="utf-8")
            werte = dict(oracle_form="1 1 2", year_ort="565 1 4", load_count="95", load_gate=m["load_gate_token"], trace_helper_fx="QAS01T",
                         done=m["done_token"])

            def antwort(key, code, text, struktur):
                werte[key+"_ec"] = str(code)
                werte[key+"_et"] = "0 0"
                werte[key+"_structure"] = struktur
                for feld, zeuge, inhalt in (("payload", "format_ucs", text),
                                            ("full", "full_format_ucs", f" {code}  0 0  {text} ")):
                    form = [len(inhalt)] if inhalt else [0, 0]
                    codes = list(map(ord, inhalt))
                    werte[key+"_"+feld] = " ".join(map(str, [8000001, *form, 8000002, *codes]))
                    werte[key+"_"+zeuge] = " ".join(map(str, [len(codes), *codes]))

            for phase in m["setup_transport_phases"]:
                k = phase["receipt_prefix"]
                werte[k+"_pre"] = werte[k+"_post"] = "1"
                antwort(k, 1, "95", "0 6412 1")
            werte["setup_ec"] = werte[k+"_full"]
            for name, test in m["tests"].items():
                werte[name+"_def_count"] = str(test["definition_lines"])
                werte[name+"_fx"] = test["alias"]
                werte[name+"_trace"] = test["trace_header"]+"".join(test["tokens"])
                antwort(name, 3, "", "2 110 0 0 0")

            if jahr:
                del werte["oracle_form"]
                anker = "563 1 1 43 0 43 1 1 2 0 2 2 1 4 1 0 0 0 2 5 252 12 1 4 1 0 0 0 2 5 252 12"
                vor = "603 1 1 4 0 4 1 1 2 0 2 1 1 0 9 0 0 9"
                zurueck = "625 1 1 3 0 3 1 1 1 0 1 1 1 1 7 0 1 7"
                protokoll = " ".join(("627", anker, anker, vor, zurueck))
                werte["year_ort"] = protokoll
            self.assertEqual(werte.keys(), m["evidence_paths"].keys())
            for key, wert in werte.items():
                (p / (key+".txt")).write_text(wert, encoding="utf-8")
            bericht = pruefe(p, QA, False, jahr=jahr)
            self.assertEqual(bericht["tests"]["year"]["abgeschlossen"], 21)
            if jahr:
                fehler = [("year_ort", x) for x in (
                    protokoll[:-2], protokoll+" 0", protokoll.replace("627", "625", 1),
                    protokoll.replace("43 0 43", "43 0 44", 1), protokoll.replace("2 0 2", "2 0 1", 1),
                    protokoll.replace("0 1 7", "0 0 7"), protokoll.replace("0 0 9", "0 0 8"),
                )] + [("year_trace", werte["year_trace"][:-5])]
            else:
                self.assertEqual(bericht["tests"]["oracle"]["abgeschlossen"], 36)
                fehler = [("oracle_trace", werte["oracle_trace"][:-5]), ("year_ec", "0"),
                          ("oracle_form", "1 1 3"), ("year_ort", "560 1 4"), ("load_count", "94"),
                          ("setup_phase_01_post", "0"), ("year_full_format_ucs", "0"), ("oracle_structure", "2 110 1 0 0")]
            for key, falsch in fehler:
                self.assertNotEqual(falsch, werte[key])
                datei = p / (key+".txt")
                datei.write_text(falsch, encoding="utf-8")
                with self.subTest(key=key), self.assertRaises(ValueError):
                    pruefe(p, QA, False, jahr=jahr)
                if key == "oracle_trace":
                    tests = json.loads((p / "ergebnis.json").read_bytes())["tests"]
                    self.assertEqual(tests["oracle"]["naechste_marke"], "R036E")
                    self.assertTrue(tests["year"]["vollstaendig"])
                datei.write_text(werte[key], encoding="utf-8")

    def test_fehlende_rohdaten_sind_kein_erfolg(self):
        with self.assertRaises((OSError, ValueError)):
            self.pruefen(self.meta, statisch=False)


if __name__ == "__main__":
    unittest.main()
