#!/usr/bin/env python3
"""Isolierte NARS2000-Prüfung L007. Kein Nachweis der Abnahme von Stufe 1."""
import argparse, hashlib, json, pathlib, subprocess, re
from lx_workspace_probe import make_canary
from stage01_authorized_source import _codes, _nested_fx_expression, HELPER_LINES
B="39e4c7c2106ae35a14dc0bb6e26e12872a8d4798"
C="ea5441ee02a548bdbf25edb6e0a31b1a4973ddf7"
D="e4d3019252acb19cede3fef87c3a6ddce3a8de63"
HAUPT="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
TEST="test/stage01_tests.apl"
KATALOG="src/source_language_catalog.apl"
KATALOG_BLOB="f47575e1c32d915836fb96556b64b58226b90005"
BLOB={"C":"461ab04f598eaa45c696662ca2b149502c3e0a53","D":"2a17c42f38f48339d60f94a932142a7106ac80f2"}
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
    p.add_argument("--modus",choices=["katalog"],required=True)
    p.add_argument("--quelle",type=pathlib.Path,required=True)
    p.add_argument("--kandidat",type=pathlib.Path,required=True)
    p.add_argument("--nachweis",type=pathlib.Path,required=True)
    p.add_argument("--werte",required=True)
    p.add_argument("--marke",required=True)
    a=p.parse_args(); st=a.zustand; commit={"C":C,"D":D}[st]
    for parent,child in [(B,C),(C,D),(D,"HEAD")]:
        git("merge-base","--is-ancestor",parent,child)
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=HAUPT:
        raise ValueError("Hauptzweig geändert.")
    for parent,child in [(B,C),(C,D)]:
        if git("diff","--name-only",parent,child).decode().splitlines()!=[TEST]:
            raise ValueError("Unzulässiger Kandidatenumfang")
    tests=lade(commit,TEST,BLOB[st]); katalog=lade(commit,KATALOG,KATALOG_BLOB)
    basis=lade(B,TEST,"8a0526560c72d431c8f448a8252e359685f49b9d")
    alt="SprachpruefungAlteKatalogform"; neu="SprachpruefungNeueKatalogform"
    name=alt if st=="C" else neu
    fun=[("SourceLanguageCatalogInit",block(katalog,"SourceLanguageCatalogInit")),("AssertEqual",block(tests,"AssertEqual")),(alt,block(tests,alt))]
    if st=="D":
        neuer=block(tests,neu)
        if "  z←,SprachpruefungAlteKatalogform anzahl" not in neuer:
            raise ValueError("Rücknahmepfad nicht aufgerufen")
        fun.append((neu,neuer))
    aufrufe=[]
    for n,variable in [(17,"CUTLET_NAMES"),(47,"MONTH_NAMES")]:
        original=[s.strip() for s in block(basis,"RunStage01Tests") if s.strip().startswith("AssertEqual (⊂,"+str(n)+") (⊂⍴"+variable+")")]
        erwartet="AssertEqual (⊂"+name+" "+str(n)+") (⊂⍴"+variable+")"
        treffer=[s.strip() for s in block(tests,"RunStage01Tests") if s.strip().startswith(erwartet)]
        if len(treffer)!=1 or len(original)!=1 or treffer[0].replace("⊂"+name+" "+str(n),"⊂,"+str(n))!=original[0]:
            raise ValueError("Katalogprüfanker weicht ab")
        aufrufe.append(treffer[0])
    schreiben=["z←QASprachSchreiben wert;ungenutzt","  ungenutzt←((,wert),⎕UCS 10) ⎕NAPPEND QASprachTie","  z←1"]
    pruefen=["z←QASprachPruefung;wert;ec",
             "  :If Stage01FXCount≠"+str(len(fun)+3),"      ⎕ERROR 'Falsche Anzahl geladener Funktionen.'","  :EndIf",
             "  QASprachSchreiben 'FUNKTIONSZAHL=',⍕Stage01FXCount",
             "  SourceLanguageCatalogInit",
             "  :If ~((,17)≡⍴CUTLET_NAMES)∧(,47)≡⍴MONTH_NAMES","      ⎕ERROR 'Kataloggrößen stimmen nicht überein.'","  :EndIf",
             "  QASprachSchreiben 'KATALOGGROESSEN=17 47'"]
    for n,aufruf in zip([17,47],aufrufe):
        ns=str(n); form=ns if st=="C" else ","+ns
        pruefen += ["  wert←"+name+" "+ns,
                    "  :If ~wert≡"+form,"      ⎕ERROR 'Form der Erwartung stimmt nicht überein.'","  :EndIf",
                    "  QASprachSchreiben 'FORM_"+ns+"="+("SKALAR" if st=="C" else "VEKTOR")+"'",
                    "  QASprachSchreiben 'AUFRUF_VOR="+ns+"'"]
        if st=="C":
            pruefen += ["  ec←⎕EC ⎕UCS "+_codes(aufruf),
                        "  QASprachSchreiben 'EC_"+ns+"=',⍕⊃ec[1]",
                        "  :If 0≠⊃ec[1]","      ⎕ERROR 'Alte Form wurde nicht wirksam zurückgenommen.'","  :EndIf"]
        else:
            pruefen += ["  "+aufruf,"  QASprachSchreiben 'AUFRUF_NACH="+ns+"'"]
    pruefen += ["  QASprachSchreiben 'PRUEFUNG_ERREICHT_ENDE=1'","  z←1"]
    marke="APL_SPRACHPRUEFUNG_L007|ZUSTAND="+st+"|QUELLE="+commit+"|MODUS="+a.modus+"|STUFE1=NICHT_ABGENOMMEN"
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
    a.nachweis.write_text(json.dumps({"zustand":st,"modus":a.modus,"quelle":commit,"pruefobjekt":BLOB[st],"katalogobjekt":KATALOG_BLOB,"kandidat_sha256":sha(kandidat),"lx_zeichen":len(aussen),"funktionen":[{"name":n,"sha256":sha("\n".join(definition).encode())} for n,definition in fun],"marke":marke,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": haupt()
