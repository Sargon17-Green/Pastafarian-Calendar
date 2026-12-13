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
BEFEHLE = [("start","156 Stage01ChunkAssert 0")]
KOPIEN = [("RunStage%02dTests"%i,"Q16L%02d"%i) for i in range(2,17)]+[("Stage16OrderProbe","Q16Rang")]
def umbau(quelle):
    einzel,plan=[],{}
    for nr,(name,neu) in enumerate(KOPIEN,2):
        original=quelle[name]
        zeilen=[original[0].replace(name,neu,1)]
        plan[neu]={}
        for pos,l in enumerate(original[1:],1):
            if not l.strip() or l.strip().startswith("⍝"):
                zeilen.append(l)
                continue
            if nr<=16 and pos==1:
                assert l.strip()=="RunStage%02dTests"%(nr-1)
                if nr==2:
                    zeilen.extend(["  Q16Ort←1","  Q16Fall←0",l])
                else:
                    zeilen.append("  Q16L%02d"%(nr-1))
                zeilen.extend(["  Q16Ort←%d"%nr,"  Q16Fall←1"])
                continue
            if nr==17 and pos==1:
                zeilen.append("  Q16Ort←17")
            if not l.lstrip().startswith(":") and (nr>=14 or pos%5==0):
                zeilen.append(f"  Q16Fall←{pos}")
                plan[neu][pos]=l
            if nr==16 and l.strip()=="befund←Stage16OrderProbe":
                zeilen.extend([l.replace("Stage16OrderProbe","Q16Rang"),"  Q16Ort←16"])
            else:
                zeilen.append(l)
            if l.strip().startswith(":For rang "):
                zeilen.append("  Q16Index←rang")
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
    phasen.append(("kette","Q16L16"))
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
    rueckgabe = schreib("⍕⎕UCS ,⍕Q16EC", str(p.with_name(p.stem+"_antwort.txt")))
    teile.append("⎕EC ⎕UCS "+_codes(rueckgabe))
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
