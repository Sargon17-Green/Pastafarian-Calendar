#!/usr/bin/env python3
"""Isolierte NARS2000-Prüfung L009. Kein Nachweis der Abnahme von Stufe 1."""
import argparse, hashlib, json, pathlib, subprocess, re
from lx_workspace_probe import make_canary
from stage01_authorized_source import _codes, _nested_fx_expression, HELPER_LINES
B="879811a088ae7a906af6eeb54b8e3c3ae7ee332c"
C="7e497e9ff329a08f8ec66476b223a25c75d46b7a"
D="95299eda1b8fdd64928c0a1fc5f43908829fa189"
HAUPT="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
ORAKEL="src/normative_oracle.apl"
BLOB={"B":"fc701a75484bef3c46f6495d4ca4acd5d2c544d0","C":"39ebe393c082f4fa986d1d020d4862a08ec243e5","D":"e7608014437d4cb25893d1ec787dcccd704081d6"}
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
def aplzahl(n):
    return str(n).replace("-","¯")+"x"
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
        if git("diff","--name-only",parent,child).decode().splitlines()!=[ORAKEL]:
            raise ValueError("Unzulässiger Kandidatenumfang")
    basis=lade(B,ORAKEL,BLOB["B"])
    orakel=lade(commit,ORAKEL,BLOB[st])
    historisch=lade("8712a5242e8626f7878a2415d4a2d907d3961486",ORAKEL,"5be0ef4186156968408578b9991fc8477ccd3a92")
    altstart="SprachpruefungAlterSummenstart"; altweg="SprachpruefungAlterSummenweg"
    neustart="SprachpruefungNeuerSummenstart"; neuweg="SprachpruefungNeuerSummenweg"
    init=block(orakel,"OracleInit"); summe=block(orakel,"PostStirSavedSum")
    original_init=block(historisch,"OracleInit"); original_summe=block(historisch,"PostStirSavedSum")
    start=altstart if st=="C" else neustart
    weg=altweg if st=="C" else neuweg
    if [s.replace("OracleInit;postStirSavedTotalName","OracleInit") for s in init if s!="  postStirSavedTotalName←"+start]!=original_init:
        raise ValueError("Initialisierungsanker weicht ab")
    if [s.replace("⍎"+weg,"+/bowls") for s in summe]!=original_summe:
        raise ValueError("Summenanker weicht ab")
    fun=[]
    for n in ("RegularMod","Save","BuildStones","GateReset"):
        b=block(orakel,n)
        if b!=block(historisch,n) or b!=block(basis,n): raise ValueError("Abhängigkeit geändert: "+n)
        fun.append((n,b))
    fun += [(altstart,block(orakel,altstart)),(altweg,block(orakel,altweg))]
    if st=="D":
        neu1=block(orakel,neustart); neu2=block(orakel,neuweg)
        if "  alt←SprachpruefungAlterSummenstart" not in neu1 or "  weg←SprachpruefungAlterSummenweg" not in neu1 or "  alt←SprachpruefungAlterSummenweg" not in neu2:
            raise ValueError("Rücknahmepfad nicht aufgerufen")
        fun += [(neustart,neu1),(neuweg,neu2)]
    fun += [("OracleInit",original_init if a.modus=="historisch" else init),
            ("PostStirSavedSum",original_summe if a.modus=="historisch" else summe)]
    schreiben=["z←QASprachSchreiben wert;ungenutzt","  ungenutzt←((,wert),⎕UCS 10) ⎕NAPPEND QASprachTie","  z←1"]
    pruefen=["z←QASprachPruefung;wert",
             "  :If Stage01FXCount≠"+str(len(fun)+3),"      ⎕ERROR 'Falsche Anzahl geladener Funktionen.'","  :EndIf",
             "  QASprachSchreiben 'FUNKTIONSZAHL=',⍕Stage01FXCount",
             "  QASprachSchreiben 'MODUS="+a.modus+"'",
             "  :If 0≠⎕NC 'PostStirSavedTotal'","      ⎕ERROR 'Summenhelfer vor Initialisierung vorhanden.'","  :EndIf",
             "  QASprachSchreiben 'HELFER_VOR=0'",
             "  QASprachSchreiben 'INIT_VOR=1'",
             "  OracleInit",
             "  QASprachSchreiben 'INIT_NACH=1'",
             "  QASprachSchreiben 'HELFER_NACH=',⍕⎕NC 'PostStirSavedTotal'",
             "  :If "+("0" if st=="C" else "3")+"≠⎕NC 'PostStirSavedTotal'","      ⎕ERROR 'Registrierung weicht ab.'","  :EndIf",
             "  :If ~(46 5)≡⍴STONES","      ⎕ERROR 'Steintabelle hat falsche Form.'","  :EndIf",
             "  :If ~(378x 1073x 2375x 6195x 10493x)≡STONES[2;]","      ⎕ERROR 'Steintabelle weicht ab.'","  :EndIf",
             "  :If ~((,0)≡GATE_INDEX)∧(,FOUNDATION_DAY)≡GATE_DAY","      ⎕ERROR 'Torinitialisierung weicht ab.'","  :EndIf",
             "  QASprachSchreiben 'INIT_DATEN_EXAKT=1'",
             "  :If ~"+weg+"≡⎕UCS "+_codes("+/bowls" if st=="C" else "PostStirSavedTotal bowls"),"      ⎕ERROR 'Summenausdruck weicht ab.'","  :EndIf",
             "  QASprachSchreiben 'AUSDRUCK_EXAKT=1'"]
    M=170141183460469231731687303715884105727
    faelle=[]
    for i,(bowls,stir) in enumerate([([1,2,3,4,5,6],1),([0,0,0,0,0,0],0),([M-1,2,3,4,5,6],2),([2,3,5,7,11,13],12)],1):
        erwartet=1+(sum(bowls)+149*stir-1)%M
        # Die historischen Werte werden erfasst, nicht als korrekt vorausgesetzt.
        aufruf="PostStirSavedSum ((⊂"+ " ".join(map(aplzahl,bowls)) +"),(⊂"+str(stir)+"))"
        pruefen += ["  QASprachSchreiben 'FALL_VOR="+str(i)+"'",
                    "  wert←"+aufruf,
                    "  QASprachSchreiben 'FORM_"+str(i)+"=',⍕⍴wert",
                    "  QASprachSchreiben 'WERT_"+str(i)+"=',⍕wert"]
        if st=="D":
            pruefen += ["  :If ~wert≡"+aplzahl(erwartet),"      ⎕ERROR 'Gespeicherte Summe weicht ab.'","  :EndIf"]
        pruefen += ["  QASprachSchreiben 'FALL_NACH="+str(i)+"'"]
        faelle.append({"nr":i,"schalen":[str(v) for v in bowls],"ruehrung":stir,"erwartet_normativ":str(erwartet)})
    pruefen += ["  QASprachSchreiben 'PRUEFUNG_ERREICHT_ENDE=1'","  z←1"]
    marke="APL_SPRACHPRUEFUNG_L009|ZUSTAND="+st+"|QUELLE="+commit+"|MODUS="+a.modus+"|STUFE1=NICHT_ABGENOMMEN"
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
    a.nachweis.write_text(json.dumps({"zustand":st,"modus":a.modus,"quelle":commit,"pruefobjekt":BLOB[st],"ausgefuehrtes_orakelobjekt":"5be0ef4186156968408578b9991fc8477ccd3a92" if a.modus=="historisch" else BLOB[st],"faelle":faelle,"kandidat_sha256":sha(kandidat),"lx_zeichen":len(aussen),"funktionen":[{"name":n,"sha256":sha("\n".join(definition).encode())} for n,definition in fun],"marke":marke,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": haupt()
