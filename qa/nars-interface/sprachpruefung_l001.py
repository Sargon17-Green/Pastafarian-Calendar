#!/usr/bin/env python3
"""Isolierte NARS2000-Prüfung L001. Kein Nachweis der Abnahme von Stufe 1."""
import argparse, hashlib, json, pathlib, subprocess, re
from lx_workspace_probe import make_canary
from stage01_authorized_source import _codes, _nested_fx_expression, HELPER_LINES
B="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
C="f3dd88846cca1fb18e7cf739bf6377538eaac197"
D="39e4c7c2106ae35a14dc0bb6e26e12872a8d4798"
TEST="test/stage01_tests.apl"
ORAKEL="src/normative_oracle.apl"
BLOB={"C":"644eaed64ab43a4228c472e45833e87909745dd6","D":"8a0526560c72d431c8f448a8252e359685f49b9d"}
QUELLEN=("WeaveMemoReset","StateRemaining","WeaveLegal","WeaveApply","WeaveCountState","WeavingUnrank")
def git(*args):
    return subprocess.check_output(["git",*args],timeout=20)
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def lade(commit,pfad,erwartet):
    roh=git("show",commit+":"+pfad)
    if blob(roh)!=erwartet: raise ValueError("Quellobjekt weicht ab: "+pfad)
    return roh.decode("utf-8")
def block(text,name):
    muster=r"(?m)^∇[ \t]+([^\r\n]+)\r?\n"
    treffer=[]
    for m in re.finditer(muster,text):
        kopf=m.group(1).split(";")[0]
        if name not in re.split(r"[\s←]+",kopf): continue
        ende=re.search(r"(?m)^∇[ \t]*$",text[m.end():])
        if ende is None: raise ValueError("Fehlendes Funktionsende: "+name)
        treffer.append([m.group(1)]+text[m.end():m.end()+ende.start()].splitlines())
    if len(treffer)!=1: raise ValueError("Funktionsanker nicht eindeutig: "+name)
    return treffer[0]
def befehle(text,name):
    zeilen=[x.strip() for x in block(text,"RunStage01Tests")]
    out=[]
    for praefix,suffix in [("AssertEqual (⊂⍎"+name+" 1)","(⊂⍴hidden)"),("AssertEqual (⊂⍎"+name+" 2)","(⊂⍴visible)"),("w1←⍎"+name+" 3","")]:
        matches=[x for x in zeilen if x.startswith(praefix) and suffix in x]
        if len(matches)!=1: raise ValueError("Prüfaufruf nicht eindeutig: "+praefix)
        out.append(matches[0])
    return out
def haupt():
    p=argparse.ArgumentParser()
    p.add_argument("--zustand",choices=["C","D"],required=True)
    p.add_argument("--modus",choices=["basis_ec","geteilt","direkt"],required=True)
    p.add_argument("--quelle",type=pathlib.Path,required=True)
    p.add_argument("--kandidat",type=pathlib.Path,required=True)
    p.add_argument("--nachweis",type=pathlib.Path,required=True)
    p.add_argument("--werte",required=True)
    p.add_argument("--marke",required=True)
    a=p.parse_args(); st=a.zustand; commit={"C":C,"D":D}[st]
    if st!="D": raise ValueError("Rücknahme C ist bereits belegt; keine Wiederholung.")
    for parent,child in [(B,C),(C,D),(D,"HEAD")]:
        git("merge-base","--is-ancestor",parent,child)
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=B:
        raise ValueError("Hauptzweig wurde seit der Vorbereitung geändert")
    for parent,child in [(B,C),(C,D)]:
        if git("diff","--name-only",parent,child).decode().splitlines()!=[TEST]:
            raise ValueError("Unzulässiger Kandidatenumfang")
    tests=lade(commit,TEST,BLOB[st])
    orakel=lade(commit,ORAKEL,"eb74a492558962e6312315ca25b6ea34a99ff340")
    alt="SprachpruefungAltAusdruck"; neu="SprachpruefungNeuAusdruck"
    name=alt if st=="C" else neu
    fun=[(n,block(orakel,n)) for n in QUELLEN]+[("AssertEqual",block(tests,"AssertEqual")),(alt,block(tests,alt))]
    if st=="D":
        neuer=block(tests,neu)
        if "  alt←SprachpruefungAltAusdruck i" not in neuer: raise ValueError("Rücknahmepfad wird nicht aufgerufen")
        fun.append((neu,neuer))
    aufrufe=befehle(tests,name)
    basis=lade(B,TEST,"c5e8b55cece309b1e5096d0186760a704ac9803b")
    basiszeilen=[x.strip() for x in block(basis,"RunStage01Tests") if x.strip().startswith("AssertEqual (⊂,7) (⊂⍴hidden)")]
    if len(basiszeilen)!=1: raise ValueError("Basisanker nicht eindeutig")
    if aufrufe[0].replace("⊂⍎"+name+" 1","⊂,7")!=basiszeilen[0]: raise ValueError("Vergleichsanker weicht ab")
    # Der historische direkte Webungsaufruf ist als fester Zeilenanker aus dem Elternobjekt belegt.
    altaufruf="altwert←WeavingUnrank (⊂1 1 1) 1"
    eltern=git("show","43639fd211e81bda5fac08ddcecec5df0fbebf13:"+TEST).decode("utf-8")
    if eltern.splitlines().count("  w1←WeavingUnrank (⊂1 1 1) 1")!=1:
        raise ValueError("Historischer Webungsanker fehlt")
    schreiben=["z←QASprachSchreiben wert;ungenutzt","  ungenutzt←((,wert),⎕UCS 10) ⎕NAPPEND QASprachTie","  z←1"]
    pruefen=["z←QASprachPruefung;hidden;visible;w1;altwert;e1;e2;e3;ea;wert",
             "  hidden←⍳7 ⋄ visible←⍳46 ⋄ w1←¯999 ⋄ altwert←¯999",
             "  :If Stage01FXCount≠"+str(len(fun)+3),"      ⎕ERROR 'Falsche Anzahl geladener Funktionen.'","  :EndIf",
             "  QASprachSchreiben 'FUNKTIONSZAHL=',⍕Stage01FXCount"]
    erwartet=["7","46","WeavingUnrank (⊂1 1 1) 1"] if st=="C" else [",7",",46","WeavingUnrank ((⊂1 1 1),(⊂1))"]
    for i,expr in enumerate(erwartet,1):
        pruefen += ["  QASprachSchreiben 'AUSDRUCK_VOR="+str(i)+"'",
                    "  :If ~("+name+" "+str(i)+")≡⎕UCS "+_codes(expr),"      ⎕ERROR 'Überlieferter Ausdruck stimmt nicht überein.'","  :EndIf",
                    "  QASprachSchreiben 'AUSDRUCK_NACH="+str(i)+"'"]
    # Drei getrennte, neue Diagnosepfade; die bereits belegte Rücknahme bleibt unangetastet.
    pruefen += ["  QASprachSchreiben 'MODUS="+a.modus+"'","  QASprachSchreiben 'AUFRUF_VOR=1'"]
    if a.modus=="basis_ec":
        pruefen += ["  e1←⎕EC ⎕UCS "+_codes(basiszeilen[0]),
                    "  QASprachSchreiben 'EC1=',⍕⊃e1[1]",
                    "  QASprachSchreiben 'ET1=',⍕⊃e1[2]",
                    "  :If ~(⊃e1[1])∊1 2 3","      ⎕ERROR 'Basisaufruf nicht bestätigt.'","  :EndIf"]
    elif a.modus=="geteilt":
        geteilt=aufrufe[0].replace("⊂⍎"+name+" 1","⊂wert")
        pruefen += ["  QASprachSchreiben 'AUSWERTUNG_VOR=1'",
                    "  wert←⍎"+name+" 1",
                    "  QASprachSchreiben 'AUSWERTUNG_NACH=1'",
                    "  QASprachSchreiben 'WERT=',⍕wert",
                    "  QASprachSchreiben 'FORM=',⍕⍴wert",
                    "  :If ~wert≡,7","      ⎕ERROR 'Erwartungsvektor stimmt nicht überein.'","  :EndIf",
                    "  QASprachSchreiben 'VERGLEICH_VOR=1'",
                    "  "+geteilt,
                    "  QASprachSchreiben 'VERGLEICH_NACH=1'"]
    else:
        pruefen += ["  "+aufrufe[0],"  QASprachSchreiben 'DIREKT_NACH=1'"]
    pruefen += ["  QASprachSchreiben 'PRUEFUNG_ERREICHT_ENDE=1'","  z←1"]
    marke="APL_SPRACHPRUEFUNG_L001|ZUSTAND="+st+"|QUELLE="+commit+"|MODUS="+a.modus+"|STUFE1=NICHT_ABGENOMMEN"
    rahmen=["z←QASprachAusfuehren;e;klasse",
             "  QASprachSchreiben 'PRUEFUNG_VOR=1'",
             "  e←⎕EC 'QASprachPruefung'",
             "  klasse←⊃e[1]",
             "  QASprachSchreiben 'PRUEF_EC=',⍕klasse",
             "  QASprachSchreiben 'PRUEF_ET=',⍕⊃e[2]",
             "  :If klasse∊1 2 3",
             "      QASprachSchreiben 'PRUEF_WERT=',⍕⊃e[3]",
             "      :If 1≡⊃e[3]",
             "          (⎕UCS "+_codes(marke)+") ⎕NAPPEND ((⎕UCS "+_codes(a.marke)+") ⎕NCREATE 0)",
             "          z←1 ⋄ :Return",
             "      :EndIf",
             "  :EndIf",
             "  (⎕UCS "+_codes(marke+"|FEHLER")+") ⎕NAPPEND ((⎕UCS "+_codes(a.marke)+") ⎕NCREATE 0)",
             "  z←0"]
    fun=[("QASprachSchreiben",schreiben)]+fun+[("QASprachPruefung",pruefen),("QASprachAusfuehren",rahmen)]
    teile=["⎕IO←1 ⋄ ⎕CT←0","QASprachTie←(⎕UCS "+_codes(a.werte)+") ⎕NCREATE 0","Stage01FXCount←0","⎕FX "+_nested_fx_expression(HELPER_LINES)]
    for n,definition in fun:
        teile.append("(⎕UCS "+_codes(n)+") Stage01Fix "+_nested_fx_expression(definition))
        if n!="QASprachSchreiben": teile.append("QASprachSchreiben 'GELADEN="+n+"'")
    teile += ["QASprachAusfuehren"]
    innen=" ⋄ ".join(teile); aussen="⎕EC ⎕UCS "+_codes(innen)
    if len(aussen)>300000: raise ValueError("Begrenzung des LX-Programms überschritten")
    roh=a.quelle.read_bytes()
    if sha(roh)!="2eba3f2eb9f826b992ffaf4054db9a09da38f4ae2687168173be4a16fd08b11b": raise ValueError("Referenzarbeitsbereich weicht ab")
    grund,meta=make_canary(roh,a.marke,mode="display")
    serial=aussen.replace("⎕","{quad}")
    if not serial.isascii() or "'" in serial or '"' in serial: raise ValueError("Ungültige LX-Darstellung")
    zeilen=grund.decode("cp1252").splitlines(keepends=True)
    pos=[i for i,line in enumerate(zeilen) if line.startswith(":"+str(meta["lx_new_global"])+"=V C ")]
    if len(pos)!=1: raise ValueError("LX-Anker nicht eindeutig")
    i=pos[0]; altzeile=zeilen[i]; end="\r\n" if altzeile.endswith("\r\n") else "\n" if altzeile.endswith("\n") else ""
    zeilen[i]=":"+str(meta["lx_new_global"])+"=V C "+str(len(aussen))+" 1 "+str(len(aussen))+" '"+serial+"'"+end
    kandidat="".join(zeilen).encode("cp1252"); zeilen[i]=altzeile
    if "".join(zeilen).encode("cp1252")!=grund: raise ValueError("Nicht örtliche Änderung des Arbeitsbereichs")
    a.kandidat.write_bytes(kandidat)
    a.nachweis.write_text(json.dumps({"zustand":st,"modus":a.modus,"quelle":commit,"pruefobjekt":BLOB[st],"orakelobjekt":"eb74a492558962e6312315ca25b6ea34a99ff340","kandidat_sha256":sha(kandidat),"lx_zeichen":len(aussen),"funktionen":[{"name":n,"sha256":sha("\n".join(definition).encode())} for n,definition in fun],"marke":marke,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": haupt()
