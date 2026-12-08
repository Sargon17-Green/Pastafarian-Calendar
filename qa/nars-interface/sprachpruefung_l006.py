#!/usr/bin/env python3
"""Isolierte NARS2000-Prüfung L006. Kein Nachweis der Abnahme von Stufe 1."""
import argparse, hashlib, json, pathlib, subprocess, re, itertools
from lx_workspace_probe import make_canary
from stage01_authorized_source import _codes, _nested_fx_expression, HELPER_LINES
B="7277708128f20fc7d9b32863cef29689fe159197"
C="7c021e0e4c472e045e222f2543394080d1010633"
D="879811a088ae7a906af6eeb54b8e3c3ae7ee332c"
HAUPT="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
ORAKEL="src/normative_oracle.apl"
BLOB={"B":"eb74a492558962e6312315ca25b6ea34a99ff340","C":"400f82cc307e96214a8a2bdd1e36a82888eb6f8b","D":"fc701a75484bef3c46f6495d4ca4acd5d2c544d0"}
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
    return str(n).replace("-","¯")
def aplvektor(seq):
    if not seq: return "⍬"
    if len(seq)==1: return ","+aplzahl(seq[0])
    return " ".join(map(aplzahl,seq))
def haupt():
    p=argparse.ArgumentParser()
    p.add_argument("--zustand",choices=["C","D"],required=True)
    p.add_argument("--modus",choices=["teil1","teil2","teil3","teil4"],required=True)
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
    for parent,child in [(B,C),(C,D)]:
        if git("diff","--name-only",parent,child).decode().splitlines()!=[ORAKEL]:
            raise ValueError("Unzulässiger Kandidatenumfang")
    basis=lade(B,ORAKEL,BLOB["B"])
    orakel=lade(commit,ORAKEL,BLOB[st])
    historisch=lade("7161824b9fcbfaca91f20d1ea492417e77003ff4",ORAKEL,"d1dd480d9a5122df2d77eba92b6ce246f5a88c91")
    alt="SprachpruefungAlterRest"; neu="SprachpruefungNeuerRest"
    name=alt if st=="C" else neu
    original=block(historisch,"BoundedUnrank")
    neu_block=block(orakel,"BoundedUnrank")
    if [s.replace(":If rem-x<0",":If (rem-x)<0") for s in original]!=block(basis,"BoundedUnrank"):
        raise ValueError("Historischer Funktionsanker weicht ab")
    if [s.replace(":If ⍎"+name,":If (rem-x)<0") for s in neu_block]!=block(basis,"BoundedUnrank"):
        raise ValueError("Kandidatenfunktion weicht ab")
    if block(orakel,"BuildBoundedDP")!=block(historisch,"BuildBoundedDP") or block(orakel,"BoundedCount")!=block(historisch,"BoundedCount"):
        raise ValueError("Abhängigkeit geändert")
    fun=[(n,block(orakel,n)) for n in ("BuildBoundedDP","BoundedCount")]
    fun += [("BoundedUnrank",original if a.modus=="historisch" else neu_block),(alt,block(orakel,alt))]
    if st=="D":
        helper=block(orakel,neu)
        if "  alt←SprachpruefungAlterRest" not in helper: raise ValueError("Rücknahmepfad nicht aufgerufen")
        fun.append((neu,helper))
    schreiben=["z←QASprachSchreiben wert;ungenutzt","  ungenutzt←((,wert),⎕UCS 10) ⎕NAPPEND QASprachTie","  z←1"]
    pruefen=["z←QASprachPruefung;rem;x;wert",
             "  :If Stage01FXCount≠"+str(len(fun)+3),"      ⎕ERROR 'Falsche Anzahl geladener Funktionen.'","  :EndIf",
             "  QASprachSchreiben 'FUNKTIONSZAHL=',⍕Stage01FXCount",
             "  QASprachSchreiben 'MODUS="+a.modus+"'",
             "  :If ~"+name+"≡⎕UCS "+_codes("rem-x<0" if st=="C" else "(rem-x)<0"),
             "      ⎕ERROR 'Überlieferter Ausdruck stimmt nicht überein.'","  :EndIf",
             "  QASprachSchreiben 'AUSDRUCK_EXAKT=1'"]
    faelle=[]
    restfaelle=[(0,0),(0,1),(1,0),(1,1),(1,2),(2,1),(2,2),(2,3),(2,-1)] if a.modus=="teil1" else []
    for rem,x in restfaelle:
        wert=rem-int(x<0) if st=="C" else int(rem-x<0)
        ausdruck="rem-x<0" if a.modus=="historisch" else "⍎"+name
        k=len(faelle)+1
        pruefen += ["  rem←"+aplzahl(rem)+" ⋄ x←"+aplzahl(x),
                    "  wert←"+ausdruck,
                    "  :If ~wert≡"+aplzahl(wert),"      ⎕ERROR 'Restprüfung weicht ab.'","  :EndIf",
                    "  QASprachSchreiben 'REST_"+str(k)+"=',⍕wert"]
        faelle.append({"art":"rest","nr":k,"eingabe":[rem,x],"erwartet":wert})
    nr=0
    # Historische Restwerte 2 und größer werden als Werte geprüft, nicht
    # als zulässige Wahrheitswerte eines alten Kontrollflusses vorausgesetzt.
    familien={
        "teil1":[(0,0,0,0),(0,1,0,0),(0,3,0,2),(1,1,1,1),(1,2,0,1)],
        "teil2":[(2,2,0,2),(5,2,1,4),(12,3,4,4)],
        "teil3":[(12,3,3,5)],
        "teil4":[(9,3,1,4),(6,2,2,4)],
    }[a.modus]
    for total,slots,lo,hi in familien:
        familie=[t for t in itertools.product(range(lo,hi+1),repeat=slots) if sum(t)==total]
        if not familie: raise ValueError("Leere Prüffamilie")
        args=f"{total} {slots} {lo} {hi}"
        pruefen += ["  :If "+str(len(familie))+"≠BoundedCount "+args,"      ⎕ERROR 'Familiengröße weicht ab.'","  :EndIf"]
        for rank,folge in enumerate(familie,1):
            nr+=1
            erwartet=tuple() if st=="C" and total>0 else folge
            pruefen += ["  wert←BoundedUnrank "+args+" "+str(rank),
                        "  :If ~wert≡"+aplvektor(erwartet),"      ⎕ERROR 'Entordnung weicht ab.'","  :EndIf",
                        "  QASprachSchreiben 'FALL_"+str(nr)+"=',⍕⍴wert",
                        "  QASprachSchreiben 'FOLGE_"+str(nr)+"=',⍕wert"]
            faelle.append({"art":"entordnung","nr":nr,"eingabe":[total,slots,lo,hi,rank],"erwartet":list(erwartet),"familiengroesse":len(familie)})
    if nr!={"teil1":6,"teil2":8,"teil3":7,"teil4":13}[a.modus]: raise ValueError("Prüfumfang weicht ab")
    pruefen += ["  QASprachSchreiben 'PRUEFUNG_ERREICHT_ENDE=1'","  z←1"]
    marke="APL_SPRACHPRUEFUNG_L006|ZUSTAND="+st+"|QUELLE="+commit+"|MODUS="+a.modus+"|STUFE1=NICHT_ABGENOMMEN"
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
    a.nachweis.write_text(json.dumps({"zustand":st,"modus":a.modus,"quelle":commit,"pruefobjekt":BLOB[st],"ausgefuehrtes_orakelobjekt":"d1dd480d9a5122df2d77eba92b6ce246f5a88c91" if a.modus=="historisch" else BLOB[st],"faelle":faelle,"kandidat_sha256":sha(kandidat),"lx_zeichen":len(aussen),"funktionen":[{"name":n,"sha256":sha("\n".join(definition).encode())} for n,definition in fun],"marke":marke,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": haupt()
