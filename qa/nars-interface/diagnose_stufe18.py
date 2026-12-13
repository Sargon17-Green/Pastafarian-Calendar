"""Diagnose der Änderungen seit Stufe 17. Keine Abnahme, keine zweite Ausführung der ursprünglichen Suite."""
import argparse
import pathlib
import re
import json
import import_stage18 as basis
from stage01_import_workspace import _codes
from stage01_fx_prefix_probe import nested_fx_expression
from chunked_fx_probe import marker_write

ENDE = "DIAGNOSE_18_BEENDET_KEINE_ABNAHME"
# Direkte Befunde und getrennte Kopien mit Positionszählern. Kein Überschreiben der Originale.
BEFEHLE = [("start","167 Stage01ChunkAssert 0")]
KOPIEN = [("RunStage%02dTests"%i,"Q18L%02d"%i) for i in range(2,19)]+[("Stage18PourProbe","Q18Rang")]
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
            if nr<=18 and pos==1:
                assert l.strip()=="RunStage%02dTests"%(nr-1)
                if nr==2:
                    zeilen.extend(["  Q18Ort←1","  Q18Fall←0",l])
                else:
                    zeilen.append("  Q18L%02d"%(nr-1))
                zeilen.extend(["  Q18Ort←%d"%nr,"  Q18Fall←1"])
                continue
            if nr==19 and pos==1:
                zeilen.append("  Q18Ort←19")
            if not l.lstrip().startswith(":") and (nr>=14 or pos%5==0):
                zeilen.append(f"  Q18Fall←{pos}")
                plan[neu][pos]=l
            if nr==18 and l.strip()=="befund←Stage18PourProbe":
                zeilen.extend([l.replace("Stage18PourProbe","Q18Rang"),"  Q18Ort←18"])
            else:
                zeilen.append(l)
            if l.strip().startswith(":For d "):
                zeilen.append("  Q18Index←d")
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
    forderung(len(teile)==98 and basis.SHA(alt.encode())==c["outer_lx_sha256"],"LX_INVENTAR")
    teile.pop()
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
        definition="⎕FX "+nested_fx_expression(zeilen)
        aufruf="⎕EC ⎕UCS "+_codes(definition)
        forderung(len(aufruf)<65000,name)
        teile.append(aufruf)
        phasen.append(("fx"+name,"Q18Ort←⎕NC '"+name+"'"))
    phasen.append(("kette","Q18L18"))
    phasen.append(("isoliert","SourceLanguageCatalogInit ⋄ MonsterBootstrapInit ⋄ OracleInit ⋄ Stage01FixturesInit ⋄ Q18Roh←Q18Rang ⋄ Q18Ende←1"))
    phasen.append(("form","Q18Ort←(720 18)≡⍴Q18Roh ⋄ Q18Index←+/,(Q18Roh[;6+⍳6]=Q18Roh[;12+⍳6]) ⋄ Q18Fall←⍴,⍕,Q18Roh[⍳360;]"))
    pfade={};codes={}
    p=pathlib.PureWindowsPath(marker)
    def schreib(wert,pfad):
        return f"({wert}) ⎕NAPPEND ((⎕UCS {_codes(pfad)}) ⎕NCREATE 0)"
    for key,befehl in phasen:
        pfad=str(p.with_name(p.stem+"_"+key+".txt"))
        pfade[key]=pfad
        innen=" ⋄ ".join(["Q18Ort←0","Q18Index←0","Q18Fall←0","Q18EC←⎕EC ⎕UCS "+_codes(befehl),
            "Q18Art←⊃Q18EC[⎕IO]","Q18Typ←⊃Q18EC[⎕IO+1]",
            schreib("⍕(Q18Art,Q18Typ,Q18Ort,Q18Index,Q18Fall)",pfad)])
        aufruf="⎕EC ⎕UCS "+_codes(innen)
        forderung(len(aufruf)<65000,key)
        teile.append(aufruf)
        codes[key]=befehl
        if key in ("kette","isoliert"):
            rohtext = schreib("⍕⎕UCS ,⍕Q18EC", str(p.with_name(p.stem+"_"+key+"_antwort.txt")))
            teile.append("⎕EC ⎕UCS "+_codes(rohtext))
    rueckgabe = schreib("⍕⎕UCS ,⍕Q18EC", str(p.with_name(p.stem+"_antwort.txt")))
    teile.append("⎕EC ⎕UCS "+_codes(rueckgabe))
    teile.append("⎕EC ⎕UCS "+_codes(marker_write(ENDE,marker)))
    neu=" ⋄ ".join(teile)
    ersatz=zeile.split("=")[0]+f"=V C {len(neu)} 1 {len(neu)} '"+neu.replace("⎕","{quad}").replace("⋄","{diamond}")+"'"
    neu_roh=text.replace(zeile,ersatz,1).encode("cp1252")
    c.update(schema="APL_GERMAN_STAGE18_DIAGNOSE_V1",test_entrypoint="DIAGNOSE",final_expression="PHASEN",marker_token=ENDE,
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
