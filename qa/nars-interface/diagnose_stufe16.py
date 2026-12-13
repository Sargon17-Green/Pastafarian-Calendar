"""Diagnose der Änderungen seit Stufe 15. Keine Abnahme, keine zweite Ausführung der ursprünglichen Suite."""
import argparse
import pathlib
import re
import json
import import_stage16 as basis
from stage01_import_workspace import _codes
from stage01_fx_prefix_probe import nested_fx_expression
from chunked_fx_probe import marker_write

ENDE = "DIAGNOSE_16_BEENDET_KEINE_ABNAHME"
# Direkte Befunde und getrennte Kopien mit Positionszählern. Kein Überschreiben der Originale.
BEFEHLE = [('start', '156 Stage01ChunkAssert 0 ⋄ SourceLanguageCatalogInit ⋄ MonsterBootstrapInit ⋄ OracleInit ⋄ Stage01FixturesInit'), ['alt', 'QARoh←OldPermutationUnrank0 0x ⋄ Q16Ort←QARoh≡1 2 3 4 5 6'], ['oberer', 'QAEnde←OldPermutationUnrank0 719x ⋄ Q16Ort←QAEnde≡6 5 4 3 2 1'], ['aktiv', 'QAErste←MonsterOrderFromValue 1x ⋄ Q16Ort←QAErste≡1 2 3 4 6 5'], ['zweite', 'QAZweite←MonsterOrderFromValue 721x ⋄ Q16Ort←QAZweite≡QAErste'], ['fehler', 'QABereich←MonsterOrderFromValue 720x'], ['referenz', 'QARef←BowlOrderFromDrop 1440x ⋄ Q16Ort←QARef≡6 5 4 3 2 1'], ['erfolg', 'QANach←⎕UCS 48+1⍴(156=156 Stage01ChunkAssert 0) ⋄ Q16Ort←1≡1↑⍴QANach'], ['pruefung', 'QABericht←Stage16OrderProbe ⋄ Q16Ort←+/1=720↑QABericht ⋄ Q16Index←+/2=720↓QABericht ⋄ Q16Fall←QABericht[1440]'], ['eins', 'Stage16OrderRegression 1x'], ['ende', 'Stage16OrderRegression 719x'], ['grenze', 'Stage16OrderRegression 720x']]
KOPIEN = [['OldPermutationUnrank0', 'Q16Alt'], ['MonsterOrderFromValue', 'Q16Aktiv'], ['Stage16OrderProbe', 'Q16Vergleich'], ['RunStage16Tests', 'Q16Schluss']]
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
            if l.strip() in ("RunStage15Tests",):
                continue
            if not l.lstrip().startswith(":"):
                zeilen.append(f"  Q16Ort←{pos}")
                plan[neu][pos]=l
            zeilen.append(l)
            if l.strip().startswith(":For i "):
                zeilen.append("  Q16Index←i")
            if l.strip().startswith(":For rang "):
                zeilen.append("  Q16Index←rang")
            if l.strip().startswith(":For fall "):
                zeilen.append("  Q16Fall←fall")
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
    forderung(len(teile)==86 and basis.SHA(alt.encode())==c["outer_lx_sha256"],"LX_INVENTAR")
    teile.pop()
    teile.pop()
    quelle={}
    for pfad,blob,n in basis.DATEIEN:
        b=basis._run_git(root,"show",basis.QUELLE+":"+pfad)
        for f in basis.parse_function_blocks(b.decode(),pfad):
            quelle[f["name"]]=basis.fx_definition_lines(f)
    kopien,plan=umbau(quelle)
    phasen=list(BEFEHLE)
    for name,zeilen in kopien:
        phasen.append(("fx"+name,"⎕FX "+nested_fx_expression(zeilen)))
    phasen.extend([['ort_alt', 'QATest←Q16Alt 0x'], ['altmitte', 'QATest←Q16Alt 413x'], ['altende', 'QATest←Q16Alt 719x'], ['ort_aktiv', 'QATest←Q16Aktiv 1x'], ['ort_vergleich', 'QATest←Q16Vergleich'], ['ort_schluss', 'Q16Schluss']])
    pfade={};codes={}
    p=pathlib.PureWindowsPath(marker)
    def schreib(wert,pfad):
        return f"({wert}) ⎕NAPPEND ((⎕UCS {_codes(pfad)}) ⎕NCREATE 0)"
    for key,befehl in phasen:
        pfad=str(p.with_name(p.stem+"_"+key+".txt"))
        pfade[key]=pfad
        innen=" ⋄ ".join(["Q16Ort←0","Q16Index←0","Q16Fall←0","Q16EC←⎕EC ⎕UCS "+_codes(befehl),
            "Q16Art←⊃Q16EC[⎕IO]","Q16Typ←⊃Q16EC[⎕IO+1]",
            schreib("⍕(Q16Art,Q16Typ,Q16Ort,Q16Index,Q16Fall)",pfad)])
        aufruf="⎕EC ⎕UCS "+_codes(innen)
        forderung(len(aufruf)<65000,key)
        teile.append(aufruf)
        codes[key]=befehl
    teile.append("⎕EC ⎕UCS "+_codes(marker_write(ENDE,marker)))
    neu=" ⋄ ".join(teile)
    ersatz=zeile.split("=")[0]+f"=V C {len(neu)} 1 {len(neu)} '"+neu.replace("⎕","{quad}").replace("⋄","{diamond}")+"'"
    neu_roh=text.replace(zeile,ersatz,1).encode("cp1252")
    c.update(schema="APL_GERMAN_STAGE16_DIAGNOSE_V1",test_entrypoint="DIAGNOSE",final_expression="PHASEN",marker_token=ENDE,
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
