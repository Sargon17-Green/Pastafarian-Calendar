#!/usr/bin/env python3
"""Isolierte NARS2000-Prüfung L008. Kein Nachweis der Abnahme von Stufe 1."""
import argparse, hashlib, json, pathlib, subprocess, re
from lx_workspace_probe import make_canary
from stage01_authorized_source import _codes, _nested_fx_expression, HELPER_LINES
B="e4d3019252acb19cede3fef87c3a6ddce3a8de63"
C="d091352ae7da5e279900680479559d756981b1a9"
D="7277708128f20fc7d9b32863cef29689fe159197"
HAUPT="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
TEST="test/stage01_tests.apl"
ORAKEL="src/normative_oracle.apl"
ORAKEL_BLOB="eb74a492558962e6312315ca25b6ea34a99ff340"
FIXTURE="test/stage01_fixtures.apl"
FIXTURE_BLOB="a6aa84274aa2880b053d5dd221b1654dbbd70a2c"
BLOB={"C":"e1e8381a5ffa3c3006778e9e471eda2a025f5fce","D":"74c6f0fcfeb915ee88dbc2cf37ef2e7f83aa161f"}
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
def haupt():
    p=argparse.ArgumentParser()
    p.add_argument("--zustand",choices=["C","D"],required=True)
    p.add_argument("--modus",choices=["historisch","ruecknahme","erneut"],required=True)
    p.add_argument("--quelle",type=pathlib.Path,required=True)
    p.add_argument("--kandidat",type=pathlib.Path,required=True)
    p.add_argument("--nachweis",type=pathlib.Path,required=True)
    p.add_argument("--werte",required=True)
    p.add_argument("--marke",required=True)
    a=p.parse_args(); st=a.zustand; commit={"C":C,"D":D}[st]
    if (st=="D")!=(a.modus=="erneut"): raise ValueError("Unzulässiger Prüfmodus")
    for parent,child in [(B,C),(C,D),(D,"HEAD")]:
        git("merge-base","--is-ancestor",parent,child)
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=HAUPT:
        raise ValueError("Hauptzweig geändert.")
    for parent,child in [(B,C),(C,D)]:
        if git("diff","--name-only",parent,child).decode().splitlines()!=[TEST]:
            raise ValueError("Unzulässiger Kandidatenumfang")
    tests=lade(commit,TEST,BLOB[st]); orakel=lade(commit,ORAKEL,ORAKEL_BLOB)
    fixture=lade(commit,FIXTURE,FIXTURE_BLOB)
    historisch=lade("4b5b272b811d4a9f1c2e5f933ce8f3f6a6027371",TEST,"d974d2a349517afba0b5d68b2c8db5800fa11df7")
    basis=lade(B,TEST,"2a17c42f38f48339d60f94a932142a7106ac80f2")
    def zeile(text):
        treffer=[s.strip() for s in block(text,"RunStage01Tests") if s.strip().startswith("AssertEqual (⊂FIX_POST_STIR_A1_SUM)")]
        if len(treffer)!=1: raise ValueError("Prüfanker nicht eindeutig")
        return treffer[0]
    alt="SprachpruefungAlterRuehraufruf"; neu="SprachpruefungNeuerRuehraufruf"
    name=alt if st=="C" else neu
    alter="PostStirSavedSum (⊂1x 2x 3x 4x 5x 6x) 1"
    neuer="PostStirSavedSum ((⊂1x 2x 3x 4x 5x 6x),(⊂1))"
    aufruf=zeile(tests)
    if aufruf.replace("⍎"+name,alter if st=="C" else neuer)!=(zeile(historisch) if st=="C" else zeile(basis)):
        raise ValueError("Prüfanker weicht ab")
    fun=[(n,block(orakel,n)) for n in ("RegularMod","Save","PostStirSavedSum")]
    fun += [("Stage01FixturesInit",block(fixture,"Stage01FixturesInit")),("AssertEqual",block(tests,"AssertEqual")),(alt,block(tests,alt))]
    if st=="D":
        neu_block=block(tests,neu)
        if "  alt←SprachpruefungAlterRuehraufruf" not in neu_block: raise ValueError("Rücknahmepfad nicht aufgerufen")
        fun.append((neu,neu_block))
    init=block(orakel,"OracleInit")
    m=[x for x in init if x.startswith("  M←")]
    start=[i for i,x in enumerate(init) if x.startswith("  postStirSavedTotalName←⎕FX")]
    if len(m)!=1 or len(start)!=1: raise ValueError("Initialisierungsanker fehlt")
    setup=init[start[0]:start[0]+4]
    if setup[-1]!="  :EndIf": raise ValueError("Helferanker weicht ab")
    schreiben=["z←QASprachSchreiben wert;ungenutzt","  ungenutzt←((,wert),⎕UCS 10) ⎕NAPPEND QASprachTie","  z←1"]
    pruefen=["z←QASprachPruefung;postStirSavedTotalName;wert",
             "  :If Stage01FXCount≠"+str(len(fun)+3),"      ⎕ERROR 'Falsche Anzahl geladener Funktionen.'","  :EndIf",
             "  QASprachSchreiben 'FUNKTIONSZAHL=',⍕Stage01FXCount"]+m+setup+[
             "  Stage01FixturesInit",
             "  :If ~FIX_POST_STIR_A1_SUM≡170x","      ⎕ERROR 'Prüferwartung weicht ab.'","  :EndIf",
             "  QASprachSchreiben 'ERWARTUNG=170'",
             "  :If ~"+name+"≡⎕UCS "+_codes(alter if st=="C" else neuer),
             "      ⎕ERROR 'Überlieferter Ausdruck stimmt nicht überein.'","  :EndIf",
             "  QASprachSchreiben 'AUSDRUCK_EXAKT=1'",
             "  QASprachSchreiben 'MODUS="+a.modus+"'",
             "  QASprachSchreiben 'AUFRUF_VOR=1'",
             "  "+(zeile(historisch) if a.modus=="historisch" else aufruf),
             "  QASprachSchreiben 'AUFRUF_NACH=1'",
             "  QASprachSchreiben 'PRUEFUNG_ERREICHT_ENDE=1'","  z←1"]
    marke="APL_SPRACHPRUEFUNG_L008|ZUSTAND="+st+"|QUELLE="+commit+"|MODUS="+a.modus+"|STUFE1=NICHT_ABGENOMMEN"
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
    if st=="C":
        rahmen=["z←QASprachAusfuehren;e;klasse",
                 "  QASprachSchreiben 'PRUEFUNG_VOR=1'",
                 "  e←⎕EC 'QASprachPruefung'",
                 "  klasse←⊃e[1]",
                 "  QASprachSchreiben 'PRUEF_EC=',⍕klasse",
                 "  QASprachSchreiben 'PRUEF_ET=',⍕⊃e[2]",
                 "  :If klasse∊1 2 3",
                 "      QASprachSchreiben 'PRUEF_WERT=',⍕⊃e[3]",
                 "  :EndIf",
                 "  (⎕UCS "+_codes(marke)+") ⎕NAPPEND ((⎕UCS "+_codes(a.marke)+") ⎕NCREATE 0)",
                 "  z←1"]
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
    a.nachweis.write_text(json.dumps({"zustand":st,"modus":a.modus,"quelle":commit,"pruefobjekt":BLOB[st],"orakelobjekt":ORAKEL_BLOB,"fixtureobjekt":FIXTURE_BLOB,"kandidat_sha256":sha(kandidat),"lx_zeichen":len(aussen),"funktionen":[{"name":n,"sha256":sha("\n".join(definition).encode())} for n,definition in fun],"marke":marke,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": haupt()
