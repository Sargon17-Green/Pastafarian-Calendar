#!/usr/bin/env python3
"""Isolierte NARS2000-Prüfung L009-Fehlerpfad. Kein Nachweis der Abnahme von Stufe 1."""
import argparse, hashlib, json, pathlib, subprocess, re
from lx_workspace_probe import make_canary
from stage01_authorized_source import _codes, _nested_fx_expression, HELPER_LINES
B="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
D="1c8c708c0f0086d13c223be9ca635c3fb295b374"
ORAKEL="src/normative_oracle.apl"
BLOB={"B":"eb74a492558962e6312315ca25b6ea34a99ff340","D":"c9fc347a73e40a3ed474b9c59ebfdcd516197047"}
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
    p.add_argument("--zustand",choices=["B","D"],required=True)
    p.add_argument("--modus",choices=["fehler"],required=True)
    p.add_argument("--quelle",type=pathlib.Path,required=True)
    p.add_argument("--kandidat",type=pathlib.Path,required=True)
    p.add_argument("--nachweis",type=pathlib.Path,required=True)
    p.add_argument("--werte",required=True)
    p.add_argument("--marke",required=True)
    a=p.parse_args(); st=a.zustand; commit={"B":B,"D":D}[st]
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=B:
        raise ValueError("Hauptzweig geändert.")
    git("merge-base","--is-ancestor",B,D)
    git("merge-base","--is-ancestor",D,"HEAD")
    orakel=lade(commit,ORAKEL,BLOB[st])
    fun=[(n,block(orakel,n)) for n in ("RegularMod","Save","BuildStones","GateReset","OracleInit")]
    ziel="OracleInit" if st=="B" else "SprachpruefungNeuerSummenstart"
    if st=="D":
        fun += [(n,block(orakel,n)) for n in ("SprachpruefungAlterSummenstart","SprachpruefungAlterSummenweg","SprachpruefungNeuerSummenstart")]
    original="  postStirSavedTotalName←⎕FX (⊂'z←PostStirSavedTotal x'),(⊂'  z←+/⊃x')" if st=="B" else "  z←⎕FX (⊂'z←PostStirSavedTotal x'),⊂koerper"
    # Bewusst ungültige Definition nur im isolierten Prüfobjekt; der Fehlerzweig bleibt unverändert.
    ersatz=original.replace("'z←PostStirSavedTotal x'","'z←'") 
    variable="postStirSavedTotalName" if st=="B" else "z"
    meldung="POSTSTIR_SAVED_TOTAL_FX_FAILED" if st=="B" else "Der Summenhelfer konnte nicht definiert werden."
    neu=[]
    injektionen=0
    for n,definition in fun:
        if n==ziel:
            if definition.count(original)!=1 or not any("⎕ERROR '"+meldung+"'" in s for s in definition):
                raise ValueError("Fehleranker weicht ab.")
            definition=definition[:]
            i=definition.index(original)
            definition[i:i+1]=[ersatz,"  QASprachSchreiben 'FX_RUECKGABE=',⍕"+variable]
            j=next(i for i,s in enumerate(definition) if "⎕ERROR '"+meldung+"'" in s)
            definition.insert(j,"      QASprachSchreiben 'FEHLERZWEIG_ERREICHT=1'")
            injektionen+=1
        neu.append((n,definition))
    if injektionen!=1: raise ValueError("Fehlerinjektion nicht eindeutig.")
    fun=neu
    schreiben=["z←QASprachSchreiben wert;ungenutzt","  ungenutzt←((,wert),⎕UCS 10) ⎕NAPPEND QASprachTie","  z←1"]
    pruefen=["z←QASprachPruefung;e",
             "  :If Stage01FXCount≠"+str(len(fun)+3),"      ⎕ERROR 'Falsche Anzahl geladener Funktionen.'","  :EndIf",
             "  QASprachSchreiben 'FUNKTIONSZAHL=',⍕Stage01FXCount",
             "  :If 0≠⎕NC 'PostStirSavedTotal'","      ⎕ERROR 'Summenhelfer bereits vorhanden.'","  :EndIf",
             "  :If 0≠⎕NC 'GATE_INDEX'","      ⎕ERROR 'Torindex bereits vorhanden.'","  :EndIf",
             "  QASprachSchreiben 'TORINDEX_VOR=0'",
             "  QASprachSchreiben 'INIT_VOR=1'",
             "  e←⎕EC 'OracleInit'",
             "  QASprachSchreiben 'INIT_EC=',⍕⊃e[1]",
             "  QASprachSchreiben 'INIT_ET=',⍕⊃e[2]",
             "  QASprachSchreiben 'HELFER_NACH=',⍕⎕NC 'PostStirSavedTotal'",
             "  :If 0≠⊃e[1]","      ⎕ERROR 'Fehler nicht ausgelöst.'","  :EndIf",
             "  :If 0≠⎕NC 'PostStirSavedTotal'","      ⎕ERROR 'Ungültiger Helfer registriert.'","  :EndIf",
             "  :If 0≠⎕NC 'GATE_INDEX'","      ⎕ERROR 'Initialisierung nach Fehler fortgesetzt.'","  :EndIf",
             "  QASprachSchreiben 'TORINDEX_NACH=0'",
             "  QASprachSchreiben 'PRUEFUNG_ERREICHT_ENDE=1'","  z←1"]
    marke="APL_SPRACHPRUEFUNG_L009_FEHLER|ZUSTAND="+st+"|QUELLE="+commit+"|MODUS="+a.modus+"|STUFE1=NICHT_ABGENOMMEN"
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
    if len(aussen)>90000: raise ValueError("Begrenzung des LX-Programms überschritten")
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
    a.nachweis.write_text(json.dumps({"zustand":st,"modus":a.modus,"quelle":commit,"pruefobjekt":BLOB[st],"injektion":{"funktion":ziel,"original":original,"ersatz":ersatz,"meldung":meldung},"kandidat_sha256":sha(kandidat),"lx_zeichen":len(aussen),"funktionen":[{"name":n,"sha256":sha("\n".join(definition).encode())} for n,definition in fun],"marke":marke,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": haupt()
