"""Diagnose der Änderungen seit Stufe 14. Keine Abnahme, keine zweite Ausführung der ursprünglichen Suite."""
import argparse
import pathlib
import re
import json
import import_stage15 as basis
from stage01_import_workspace import _codes
from stage01_fx_prefix_probe import nested_fx_expression
from chunked_fx_probe import marker_write

ENDE = "DIAGNOSE_15_BEENDET_KEINE_ABNAHME"
# Direkte Befunde und getrennte Kopien mit Positionszählern. Kein Überschreiben der Originale.
BEFEHLE = [
 ("start","151 Stage01ChunkAssert 0 ⋄ SourceLanguageCatalogInit ⋄ MonsterBootstrapInit ⋄ OracleInit ⋄ Stage01FixturesInit"),
 ("tabelle","QATab←MonsterGrindTable"),
 ("zeilen","QAZeilen←Stage15GrindProbe"),
 ("indirekt","QALokal←12 5⍴0 ⋄ QAG←1 ⋄ QAAlt←LegacyGrindTable ⋄ QALokal[QAG+1;]←QAAlt[QAG;] ⋄ Q15Ort←QALokal[2;]≡VISIBLE_GRINDS[1;]"),
 ("block","QANeu←12 5⍴(5⍴0),,LegacyGrindTable ⋄ Q15Ort←(0 0 0 0 0)≡QANeu[1;] ⋄ Q15Index←VISIBLE_GRINDS≡QANeu[1+⍳11;]"),
 ("form","Q15Ort←(12 5)≡⍴QATab ⋄ Q15Index←VISIBLE_GRINDS≡QATab[1+⍳11;] ⋄ Q15Fall←(0 0 0 0 0)≡QATab[1;]"),
 ("daten","QAGrund←¯15055671x ⋄ QAWerte←QAGrund PatchedCounts QAGrund ⋄ QASteine←GetStoneTableThroughLegacyBuilder ⋄ QAAblage←QAWerte BuildHiddenWithBackwardStorage QASteine ⋄ QAPaket←(⊂QASteine),(⊂QAAblage)"),
 ("kopie","QAKopie←(⊂QASteine[⍳46;]),(⊂QAAblage[⍳7])"),
 ("eingabe","AssertEqual (⊂QAKopie) (⊂QAPaket) (⊂'Eingabe')"),
 ("eintritt","QAStart←(⊂QAWerte),(⊂QASteine),(⊂46⍴0x),(⊂QAAblage) ⋄ QATropfen←1 OneVisibleDrop QAStart"),
 ("anwender","QASichtbar←QAWerte MonsterVisible QAPaket"),
 ("sichtbar","QATest←Stage15VisibleProbe"),
 ("vergleich","QARef←QAGrund WorkCounts QAGrund ⋄ QASoll←QARef BuildVisible (BuildHidden QARef) ⋄ Q15Ort←QASoll[1]≡QATropfen ⋄ Q15Index←+/QASoll=QASichtbar ⋄ Q15Fall←QASoll≡QASichtbar"),
 ("erster","Q15Ort←QASoll[1]≡QATropfen ⋄ Q15Index←+/QASoll=QASichtbar ⋄ Q15Fall←(,46)≡⍴QASichtbar"),
 ("formtest","AssertEqual (⊂,46) (⊂⍴QASichtbar) (⊂'Die Produktion liefert 46 sichtbare Tropfen')"),
 ("formalt","AssertEqual (⊂(1⍴46)) (⊂⍴QASichtbar) (⊂'Die Produktion liefert 46 sichtbare Tropfen')"),
 ("reihen","Q15Ort←+/QAZeilen ⋄ Q15Index←QAPaket≡QAKopie ⋄ Q15Fall←QAWerte≡QAWerte[⍳5]"),
]
KOPIEN = [
 ("MonsterGrindTable","Q15Tabelle"),
 ("OneVisibleDrop","Q15Tropfen"),
 ("MonsterVisible","Q15Folge"),
 ("Stage15VisibleProbe","Q15Sichtbar"),
 ("RunStage14Tests","Q15Vorher"),
 ("RunStage15Tests","Q15Schluss")
]
def umbau(quelle):
    einzel,plan=[],{}
    for nr,(name,neu) in enumerate(KOPIEN,1):
        original=quelle[name]
        zeilen=[original[0].replace(name,neu,1)]
        plan[neu]={}
        for pos,l in enumerate(original[1:],1):
            if not l.strip() or l.strip().startswith("⍝"):
                zeilen.append(l)
                continue
            if l.strip() in ("RunStage13Tests","RunStage14Tests"):
                continue
            if not l.lstrip().startswith(":"):
                zeilen.append(f"  Q15Ort←{pos}")
                plan[neu][pos]=l
            zeilen.append(l)
            if l.strip().startswith(":For g ") or l.strip()==":Repeat":
                zeilen.append("  Q15Index←g")
            if l.strip().startswith(":For i "):
                zeilen.append("  Q15Index←i")
            if l.strip().startswith(":For fall "):
                zeilen.append("  Q15Fall←fall")
        einzel.append((neu,zeilen))
    return einzel,plan

def bauen(raw,root,marker):
    roh,c,m=basis.bauen(raw,root,marker)
    forderung=basis.fordere
    text=roh.decode("cp1252")
    alte=[l for l in text.splitlines() if "'{quad}EC {quad}UCS " in l]
    forderung(len(alte)==1,"LX")
    zeile=alte[0]
    alt=zeile.split("'")[1].replace("{quad}","⎕").replace("{diamond}","⋄")
    teile=alt.split(" ⋄ ")
    forderung(len(teile)==80 and basis.SHA(alt.encode())==c["outer_lx_sha256"],"LX_INVENTAR")
    teile.pop()
    quelle={}
    for pfad,blob,n in basis.DATEIEN:
        b=basis._run_git(root,"show",basis.QUELLE+":"+pfad)
        for f in basis.parse_function_blocks(b.decode(),pfad):
            quelle[f["name"]]=basis.fx_definition_lines(f)
    kopien,plan=umbau(quelle)
    phasen=list(BEFEHLE)
    # Unter neuen Namen den zweiten Tabellenaufbau mit unverändertem Altleser prüfen.
    alternativen={"OneVisibleDrop":"Q15BlockTropfen","MonsterVisible":"Q15BlockFolge","Stage15VisibleProbe":"Q15BlockProbe"}
    for name,neu in alternativen.items():
        zeilen=[]
        for l in quelle[name]:
            for von,nach in alternativen.items():
                l=l.replace(von,nach)
            l=l.replace("tabelle←MonsterGrindTable","tabelle←12 5⍴(5⍴0),,LegacyGrindTable")
            zeilen.append(l)
        kopien.append((neu,zeilen))
    for name,zeilen in kopien:
        phasen.append(("fx"+name,"⎕FX "+nested_fx_expression(zeilen)))
    phasen.extend([("ort_tabelle","QARoh←Q15Tabelle"),("ort_tropfen","QAEins←1 Q15Tropfen QAStart"),("ort_folge","QAFolge←QAWerte Q15Folge QAPaket"),("ort_sichtbar","QAWert←Q15Sichtbar"),("ort_vorher","Q15Vorher"),("ort_schluss","Q15Schluss"),
        ("block_eins","QAErsatz←1 Q15BlockTropfen QAStart ⋄ Q15Ort←QAErsatz≡QASoll[1]"),
        ("block_folge","QAErsatzfolge←QAWerte Q15BlockFolge QAPaket ⋄ Q15Ort←QAErsatzfolge≡QASoll ⋄ Q15Index←+/QAErsatzfolge=QASoll"),
        ("block_probe","QABlockVergleich←Q15BlockProbe ⋄ Q15Ort←+/QABlockVergleich")])
    pfade={};codes={}
    p=pathlib.PureWindowsPath(marker)
    def schreib(wert,pfad):
        return f"({wert}) ⎕NAPPEND ((⎕UCS {_codes(pfad)}) ⎕NCREATE 0)"
    for key,befehl in phasen:
        pfad=str(p.with_name(p.stem+"_"+key+".txt"))
        pfade[key]=pfad
        innen=" ⋄ ".join(["Q15Ort←0","Q15Index←0","Q15Fall←0","Q15EC←⎕EC ⎕UCS "+_codes(befehl),
            "Q15Art←⊃Q15EC[⎕IO]","Q15Typ←⊃Q15EC[⎕IO+1]",
            schreib("⍕(Q15Art,Q15Typ,Q15Ort,Q15Index,Q15Fall)",pfad)])
        aufruf="⎕EC ⎕UCS "+_codes(innen)
        forderung(len(aufruf)<65000,key)
        teile.append(aufruf)
        codes[key]=befehl
    teile.append("⎕EC ⎕UCS "+_codes(marker_write(ENDE,marker)))
    neu=" ⋄ ".join(teile)
    ersatz=zeile.split("=")[0]+f"=V C {len(neu)} 1 {len(neu)} '"+neu.replace("⎕","{quad}").replace("⋄","{diamond}")+"'"
    neu_roh=text.replace(zeile,ersatz,1).encode("cp1252")
    c.update(schema="APL_GERMAN_STAGE15_DIAGNOSE_V1",test_entrypoint="DIAGNOSE",final_expression="PHASEN",marker_token=ENDE,
             probe_paths=pfade,candidate_sha256=basis.SHA(neu_roh),outer_lx_chars=len(neu),outer_lx_sha256=basis.SHA(neu.encode()),
             diagnose_plan=plan,diagnose_ausdruecke=codes)
    del c["final_inner_sha256"]
    return neu_roh,c,m

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("repo-root","source","candidate","receipt"):
        p.add_argument("--"+k,required=True,type=pathlib.Path)
    p.add_argument("--marker",required=True)
    a=p.parse_args()
    roh,c,m=bauen(a.source.read_bytes(),a.repo_root,a.marker)
    a.candidate.write_bytes(roh)
    a.receipt.write_text(json.dumps(c,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    a.receipt.with_name("source_manifest.json").write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
