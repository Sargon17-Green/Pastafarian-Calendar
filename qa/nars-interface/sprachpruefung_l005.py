#!/usr/bin/env python3
"""Isolierte NARS2000-Prüfung L005. Kein Nachweis der Abnahme von Stufe 1."""
import argparse, hashlib, json, pathlib, subprocess, re
from lx_workspace_probe import make_canary
from stage01_authorized_source import _codes, _nested_fx_expression, HELPER_LINES
B="95299eda1b8fdd64928c0a1fc5f43908829fa189"
C="3bc744da17b8541e162ded5c6e09ab56153f2805"
D="e50ef6419853a851d2a4572ce215a51a85bfaa58"
HAUPT="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
CAT="src/source_language_catalog.apl"
TEST="test/stage01_tests.apl"
DOC="KANONISCHE_NAMENSKORREKTUR_DE.md"
LOCK="CANONICAL_NAMES_LOCK.sha256"
BLOBS={
"B":["f47575e1c32d915836fb96556b64b58226b90005","74c6f0fcfeb915ee88dbc2cf37ef2e7f83aa161f","9b67fc2e40bcd40b32e0cf8e1b52e469d3de960d","eb606c95b9be9e6d8d638aa2431d1da6ad260af3"],
"C":["6acbf94f8b9668cbe28d82961ac73ec500c08994","ce9ad4ff4687642a0b0d35a39e81ff4a9ef48ac1","91719ddaf4bb6465dded43c5c67d77423cd24f37","fb837ef469de0e2f67bfc7999a140affe380ddf3"],
"D":["0f8e7594a00b7f2ad822335960d89af31ed6b620","7dc35d919e7436f0648660980f3fcfb11b72f283","c3e00fa3bc7ca984f6e512eae45bc16b4e79e5c8","92dc518b2ca1aa2a7cbcd659f37ddfcbb4d05805"]}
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
    if st!="D": raise ValueError("Rücknahme bereits belegt; keine Wiederholung.")
    for parent,child in [(B,C),(C,D),(D,"HEAD")]:
        git("merge-base","--is-ancestor",parent,child)
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=HAUPT:
        raise ValueError("Hauptzweig geändert.")
    pfade=[CAT,TEST,DOC,LOCK]
    for parent,child in [(B,C),(C,D)]:
        if sorted(git("diff","--name-only",parent,child).decode().splitlines())!=sorted(pfade):
            raise ValueError("Unzulässiger Kandidatenumfang")
    daten={}
    for zustand,ref in [("B",B),("C",C),("D",D)]:
        katalog,tests,doku,sperre=[lade(ref,pfad,h) for pfad,h in zip(pfade,BLOBS[zustand])]
        if sperre!=sha(katalog.encode("utf-8"))+"  "+CAT+"\n":
            raise ValueError("Sperre stimmt nicht mit dem Git-Objekt überein.")
        if sha((katalog+"\n").encode("utf-8"))==sperre.split()[0]:
            raise ValueError("Negativkontrolle der Sperre fehlgeschlagen.")
        daten[zustand]=(katalog,tests,doku,sperre)
    katalog,tests,doku,sperre=daten[st]
    basis=daten["B"][0]
    alt="SprachpruefungAlteNamensprobe"; neu="SprachpruefungNeueNamensprobe"
    name=alt if st=="C" else neu
    erwartet="Papyrusstaude" if st=="C" else "Zypergras"
    falsch="Zypergras" if st=="C" else "Papyrusstaude"
    def liste(var):
        treffer=[s.split("←",1)[1] for s in block(basis,"SourceLanguageCatalogInit") if s.startswith("  "+var+"←")]
        if len(treffer)!=1: raise ValueError("Referenzliste nicht eindeutig.")
        namen=re.findall("'([^']*)'",treffer[0])
        return namen
    schnitzel=liste("CUTLET_NAMES"); monate=liste("MONTH_NAMES")
    if len(schnitzel)!=17 or len(monate)!=47 or schnitzel[7]!="Zypergras":
        raise ValueError("Referenzkatalog weicht ab.")
    schnitzel[7]=erwartet
    def apl_liste(namen):
        return " ".join("'"+n.replace("'","''")+"'" for n in namen)
    fun=[]
    for n in ("SprachpruefungAlterSchnitzelname","SprachpruefungAlteNamen","SprachpruefungAltePruefnamen"):
        fun.append((n,block(katalog,n)))
    if st=="D":
        for n,altname in [("SprachpruefungNeueNamen","SprachpruefungAlteNamen"),("SprachpruefungNeuePruefnamen","SprachpruefungAltePruefnamen")]:
            f=block(katalog,n)
            if "  z←"+altname+" namen" not in f: raise ValueError("Rücknahmepfad fehlt.")
            fun.append((n,f))
    for n in ("SourceLanguageCatalogInit","SourceLanguageCatalogSnapshot","SourceLanguageCatalogValidateCandidate","SourceLanguageCatalogValidate","CutletNameByIndex","MonthNameByIndex"):
        fun.append((n,block(katalog,n)))
    fun += [("AssertEqual",block(tests,"AssertEqual")),(alt,block(tests,alt))]
    if st=="D":
        f=block(tests,neu)
        if "  alt←SprachpruefungAlteNamensprobe" not in f: raise ValueError("Unabhängiger Prüfpfad fehlt.")
        fun.append((neu,f))
    anker=[s.strip() for s in block(tests,"RunStage01Tests") if s.strip().startswith("AssertEqual (⊂"+name+") (⊂CutletNameByIndex 8)")]
    if len(anker)!=1: raise ValueError("Prüfanker nicht eindeutig.")
    if not doku.startswith(daten["B"][2]) or "zeitweilige Rücknahme" not in doku or (st=="D" and "Der wirksame Name am Index 8 ist Zypergras." not in doku):
        raise ValueError("Dokumentation stimmt nicht überein.")
    schreiben=["z←QASprachSchreiben wert;ungenutzt","  ungenutzt←((,wert),⎕UCS 10) ⎕NAPPEND QASprachTie","  z←1"]
    pruefen=["z←QASprachPruefung;snapshot;kopie;namen",
             "  :If Stage01FXCount≠"+str(len(fun)+3),"      ⎕ERROR 'Falsche Anzahl geladener Funktionen.'","  :EndIf",
             "  QASprachSchreiben 'FUNKTIONSZAHL=',⍕Stage01FXCount",
             "  SourceLanguageCatalogInit",
             "  :If ~SourceLanguageCatalogValidate","      ⎕ERROR 'Katalog ungültig.'","  :EndIf",
             "  :If ~CUTLET_NAMES≡QAErwarteteSchnitzel","      ⎕ERROR 'Schnitzelnamen weichen ab.'","  :EndIf",
             "  :If ~MONTH_NAMES≡QAErwarteteMonate","      ⎕ERROR 'Monatsnamen weichen ab.'","  :EndIf",
             "  :If ~((⍳17)≡CUTLET_CANONICAL_INDEX)∧(⍳47)≡MONTH_CANONICAL_INDEX","      ⎕ERROR 'Indizes weichen ab.'","  :EndIf",
             "  QASprachSchreiben 'KATALOG_EXAKT=64'",
             "  "+anker[0],
             "  QASprachSchreiben 'NAME8=',CutletNameByIndex 8",
             "  snapshot←SourceLanguageCatalogSnapshot",
             "  :If ~SourceLanguageCatalogValidateCandidate snapshot","      ⎕ERROR 'Unveränderte Kopie abgelehnt.'","  :EndIf",
             "  kopie←snapshot ⋄ namen←⊃kopie[5] ⋄ namen[8]←⊂'"+falsch+"' ⋄ kopie[5]←⊂namen",
             "  :If SourceLanguageCatalogValidateCandidate kopie","      ⎕ERROR 'Falscher Name akzeptiert.'","  :EndIf",
             "  QASprachSchreiben 'FALSCHER_NAME_ABGELEHNT=1'",
             "  kopie←snapshot ⋄ namen←⊃kopie[3] ⋄ namen[8]←9 ⋄ kopie[3]←⊂namen",
             "  :If SourceLanguageCatalogValidateCandidate kopie","      ⎕ERROR 'Falscher Index akzeptiert.'","  :EndIf",
             "  QASprachSchreiben 'FALSCHER_INDEX_ABGELEHNT=1'",
             "  :If ~SourceLanguageCatalogValidate","      ⎕ERROR 'Globaler Katalog verändert.'","  :EndIf",
             "  QASprachSchreiben 'GLOBAL_UNVERAENDERT=1'",
             "  QASprachSchreiben 'PRUEFUNG_ERREICHT_ENDE=1'","  z←1"]
    marke="APL_SPRACHPRUEFUNG_L005|ZUSTAND="+st+"|QUELLE="+commit+"|MODUS="+a.modus+"|STUFE1=NICHT_ABGENOMMEN"
    rahmen=["z←QASprachAusfuehren;e;klasse",
             "  QASprachSchreiben 'PRUEFUNG_VOR=1'",
             "  e←⎕EC 'QASprachPruefung'",
             "  klasse←⊃e[1]",
             "  QASprachSchreiben 'PRUEF_EC=',⍕klasse",
             "  QASprachSchreiben 'PRUEF_ET=',⍕⊃e[2]",
             "  :If klasse∊1 2 3",
             "      QASprachSchreiben 'PRUEF_WERT=',⍕⊃e[3]",
             "      :If 1≡⊃e[3]",
             "          QAMarke ⎕NAPPEND (QAMarkenpfad ⎕NCREATE 0)",
             "          z←1 ⋄ :Return",
             "      :EndIf",
             "  :EndIf",
             "  (QAMarke,'|FEHLER') ⎕NAPPEND (QAMarkenpfad ⎕NCREATE 0)",
             "  z←0"]
    fun=[("QASprachSchreiben",schreiben)]+fun+[("QASprachPruefung",pruefen),("QASprachAusfuehren",rahmen)]
    teile=["⎕IO←1 ⋄ ⎕CT←0","QASprachTie←(⎕UCS "+_codes(a.werte)+") ⎕NCREATE 0","Stage01FXCount←0","⎕FX "+_nested_fx_expression(HELPER_LINES)]
    # Unabhängige Referenzwerte nur einmal im äußeren Transport kodieren.
    teile += ["QAErwarteteSchnitzel←"+apl_liste(schnitzel),"QAErwarteteMonate←"+apl_liste(monate),
              "QAMarke←⎕UCS "+_codes(marke),"QAMarkenpfad←⎕UCS "+_codes(a.marke)]
    for n,definition in fun:
        teile.append("(⎕UCS "+_codes(n)+") Stage01Fix "+_nested_fx_expression(definition))
        if n!="QASprachSchreiben": teile.append("QASprachSchreiben 'GELADEN="+n+"'")
    teile += ["QASprachAusfuehren"]
    innen=" ⋄ ".join(teile); aussen="⎕EC ⎕UCS "+_codes(innen)
    if len(aussen)>90000: raise ValueError("Begrenzung des LX-Programms überschritten: "+str(len(aussen)))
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
    a.nachweis.write_text(json.dumps({"zustand":st,"modus":a.modus,"quelle":commit,"quellobjekte":dict(zip(pfade,BLOBS[st])),"sperre":sperre.strip(),"name8":erwartet,"namensliste":schnitzel+monate,"kandidat_sha256":sha(kandidat),"lx_zeichen":len(aussen),"funktionen":[{"name":n,"sha256":sha("\n".join(definition).encode())} for n,definition in fun],"marke":marke,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": haupt()
