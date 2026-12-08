#!/usr/bin/env python3
"""Gesonderte Ablaufspur am Sprachkandidaten; keine Stufenabnahme."""
import argparse,hashlib,json,pathlib,subprocess
from lx_workspace_probe import make_canary
from stage01_authorized_source import parse_function_blocks,fx_definition_lines,_codes,_nested_fx_expression,HELPER_LINES
B="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
D="1c8c708c0f0086d13c223be9ca635c3fb295b374"
DATEIEN=[
 ("src/monster_bootstrap.apl","cb94d203116afa32fb55b8ff74b8569d6e03d02c","cb94d203116afa32fb55b8ff74b8569d6e03d02c",13,13),
 ("src/normative_oracle.apl","eb74a492558962e6312315ca25b6ea34a99ff340","c9fc347a73e40a3ed474b9c59ebfdcd516197047",69,75),
 ("src/source_language_catalog.apl","f47575e1c32d915836fb96556b64b58226b90005","0f8e7594a00b7f2ad822335960d89af31ed6b620",6,11),
 ("test/stage01_fixtures.apl","a6aa84274aa2880b053d5dd221b1654dbbd70a2c","a6aa84274aa2880b053d5dd221b1654dbbd70a2c",1,1),
 ("test/stage01_tests.apl","c5e8b55cece309b1e5096d0186760a704ac9803b","7dc35d919e7436f0648660980f3fcfb11b72f283",6,14)]
NEU=set("SprachpruefungAlterSummenstart SprachpruefungAlterSummenweg SprachpruefungNeuerSummenstart SprachpruefungNeuerSummenweg SprachpruefungAlterRest SprachpruefungNeuerRest SprachpruefungAlterSchnitzelname SprachpruefungAlteNamen SprachpruefungAltePruefnamen SprachpruefungNeueNamen SprachpruefungNeuePruefnamen SprachpruefungAltAusdruck SprachpruefungNeuAusdruck SprachpruefungAlteKatalogform SprachpruefungNeueKatalogform SprachpruefungAlterRuehraufruf SprachpruefungNeuerRuehraufruf SprachpruefungAlteNamensprobe SprachpruefungNeueNamensprobe".split())
GEAENDERT=set("OracleInit PostStirSavedSum BoundedUnrank Year5000 SourceLanguageCatalogInit SourceLanguageCatalogValidateCandidate RunStage01Tests".split())
def git(*args): return subprocess.check_output(["git",*args],timeout=30)
def sha(b): return hashlib.sha256(b).hexdigest()
def laden(ref,pfad,h):
    b=git("show",ref+":"+pfad)
    if hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!=h: raise ValueError("Quellobjekt weicht ab: "+pfad)
    return b.decode("utf-8")
def schreib(wert,pfad):
    return "(⎕UCS "+_codes(wert)+") ⎕NAPPEND ((⎕UCS "+_codes(pfad)+") ⎕NCREATE 0)"
def haupt():
    p=argparse.ArgumentParser()
    for n in ("quelle","kandidat","nachweis"): p.add_argument("--"+n,type=pathlib.Path,required=True)
    p.add_argument("--marke",required=True)
    a=p.parse_args()
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=B: raise ValueError("Hauptzweig geändert.")
    git("merge-base","--is-ancestor",B,D);git("merge-base","--is-ancestor",D,"HEAD")
    if len(git("rev-list","--ancestry-path",B+".."+D).splitlines())!=21: raise ValueError("Kandidatengeschichte weicht ab.")
    alt={};neu={};dateien=[];quellbloecke={}
    for pfad,h1,h2,c1,c2 in DATEIEN:
        vorher=parse_function_blocks(laden(B,pfad,h1),pfad);nachher=parse_function_blocks(laden(D,pfad,h2),pfad)
        if len(vorher)!=c1 or len(nachher)!=c2: raise ValueError("Dateiinventar weicht ab.")
        for block in vorher:
            if block["name"] in alt: raise ValueError("Doppelter Name.")
            alt[block["name"]]=fx_definition_lines(block)
        for block in nachher:
            if block["name"] in neu: raise ValueError("Doppelter Name.")
            neu[block["name"]]=fx_definition_lines(block)
            quellbloecke[block["name"]]=block
        dateien.append({"pfad":pfad,"objekt":h2,"anzahl":c2})
    if len(alt)!=95 or len(neu)!=114 or set(alt)-set(neu) or set(neu)-set(alt)!=NEU or {n for n in alt if alt[n]!=neu[n]}!=GEAENDERT: raise ValueError("Funktionsinventar weicht ab.")
    pfad=pathlib.PureWindowsPath(a.marke)
    def neben(n):return str(pfad.with_name(pfad.stem+"_"+n+".txt"))
    namen=list(neu)
    teile=[];belege=[];spuren={}
    # Die unveränderte Suite scheitert an Zeile 389; die historische
    # Vergleichsprobe belegt dieselbe Skalarkollision an Zeilen 315/316.
    # Ausschließlich im Prüfobjekt werden zwei Form-Aliasse verwendet.
    name="RunStage01Tests"
    original=neu[name]
    geaendert=[original[0]]
    ersetzungen={}
    for i,s in enumerate(original[1:],1):
        nummer=quellbloecke[name]["start_line"]+i
        t=s.strip()
        if nummer in (389,390):
            index=nummer-388
            anker=f"AssertEqual (⊂6) (⊂⍴⊃s1[{index}])"
            if s.count(anker)!=1:raise ValueError("Formanker weicht ab.")
            neuzeile=s.replace(anker,anker.replace("(⊂6)","(⊂,6)"))
            ersetzungen[neuzeile]=s
            spuren[str(nummer)]={"funktion":name,"zeile":nummer,"bis_zeile":nummer,"anweisung":s,"art":"formalias","pruefanweisung":neuzeile}
            geaendert += [f"  QASprachSpur 'V {nummer}'",
                           f"  QASprachSpur 'W {index} FORM=',⍕⍴⊃s1[{index}]",
                           f"  QASprachSpur 'W {index} RANG=',⍕≢⍴⊃s1[{index}]",
                           f"  QASprachSpur 'W {index} SKALAR=',⍕6≡⍴⊃s1[{index}]",
                           f"  QASprachSpur 'W {index} VEKTOR=',⍕(,6)≡⍴⊃s1[{index}]",
                           f"  QASprachSpur 'W {index} INHALT=',⍕⊃s1[{index}]",
                           neuzeile,f"  QASprachSpur 'N {nummer}'"]
        elif nummer in (392,393,394,395,397,398,399,401):
            if not t or t.startswith(":") or t.startswith("⍝"):raise ValueError("Spuranker weicht ab.")
            spuren[str(nummer)]={"funktion":name,"zeile":nummer,"bis_zeile":nummer,"anweisung":s,"art":"anweisung"}
            geaendert += [f"  QASprachSpur 'V {nummer}'",s,f"  QASprachSpur 'N {nummer}'"]
        else:
            geaendert.append(s)
    if sorted(map(int,spuren))!=[389,390,392,393,394,395,397,398,399,401] or len(ersetzungen)!=2:
        raise ValueError("Anweisungsinventar weicht ab.")
    if [ersetzungen.get(s,s) for s in geaendert if not s.strip().startswith("QASprachSpur '")]!=original:
        raise ValueError("Rückvergleich der Prüf-Aliasse fehlgeschlagen.")
    neu[name]=geaendert
    if not spuren:raise ValueError("Leere Ablaufspur.")
    # Jede Funktion wird genau einmal mit unverändertem Quellblock importiert.
    # Einzelne große Testdefinitionen werden in einem eigenen kontrollierten Ausdruck geladen.
    for start in range(0,len(namen)):
        n=namen[start];k=start+1
        token=f"SPRACHPRUEFUNG_IMPORT|QUELLE={D}|NACH={k:03d}|NAME={n}"
        ziel=neben(f"nach_{k:03d}")
        programm=[]
        if start==0: programm+=["⎕IO←1 ⋄ ⎕CT←0","Stage01FXCount←0","⎕FX "+_nested_fx_expression(HELPER_LINES)]
        programm+=["(⎕UCS "+_codes(n)+") Stage01Fix "+_nested_fx_expression(neu[n]),f"{k} QASprachZaehler 0",schreib(token,ziel)]
        # Zählerprüfung muss bereits beim ersten Import definiert sein.
        if start==0: programm.insert(3,"⎕FX "+_nested_fx_expression(["z←erwartet QASprachZaehler dummy","  :If erwartet≠Stage01FXCount","      ⎕ERROR 'Importzähler weicht ab.'","  :EndIf","  z←1"]))
        inner=" ⋄ ".join(programm)
        if len(inner)>=65000:raise ValueError("Einzelprogramm zu groß: "+n)
        teile.append(inner)
        belege.append({"nach":k,"name":n,"pfad":ziel,"token":token,"definition_sha256":sha("\n".join(neu[n]).encode("utf-8"))})
    starttoken="SPRACHPRUEFUNG_SUITE_BEGINN|QUELLE="+D
    endtoken="SPRACHPRUEFUNG_SUITE_RUECKKEHR|QUELLE="+D
    ende="SPRACHPRUEFUNG_GESAMT_BELEGE_ERFASST|QUELLE="+D+"|STUFE1=NICHT_ABGENOMMEN"
    # Keine Änderung an RunStage01Tests, keine Ersatztests und kein Abnahmetoken.
    teile.append("QASprachSpurTie←(⎕UCS "+_codes(neben("spur"))+") ⎕NCREATE 0 ⋄ ⎕FX "+_nested_fx_expression(["z←QASprachSpur wert;ungenutzt","  ungenutzt←(wert,⎕UCS 10) ⎕NAPPEND QASprachSpurTie","  z←1"]))
    test="114 QASprachZaehler 0 ⋄ "+schreib(starttoken,neben("beginn"))+" ⋄ RunStage01Tests ⋄ "+schreib(endtoken,neben("rueckkehr"))
    capture="QASprachSuiteEC←⎕EC ⎕UCS "+_codes(test)
    teile.append(capture)
    for feld,ausdruck in [("ec","⊃QASprachSuiteEC[1]"),("et","⊃QASprachSuiteEC[2]")]:
        teile.append("(,⍕"+ausdruck+") ⎕NAPPEND ((⎕UCS "+_codes(neben(feld))+") ⎕NCREATE 0)")
    teile.append(schreib(ende,a.marke))
    outer=" ⋄ ".join("⎕EC ⎕UCS "+_codes(t) for t in teile)
    if len(outer)>3000000:raise ValueError("Gesamttransport zu groß.")
    serial=outer.replace("⎕","{quad}").replace("⋄","{diamond}")
    if not serial.isascii() or "'" in serial or '"' in serial or serial.replace("{quad}","⎕").replace("{diamond}","⋄")!=outer:raise ValueError("Transport nicht umkehrbar.")
    raw=a.quelle.read_bytes()
    if sha(raw)!="2eba3f2eb9f826b992ffaf4054db9a09da38f4ae2687168173be4a16fd08b11b":raise ValueError("Referenzarbeitsbereich weicht ab.")
    base,meta=make_canary(raw,a.marke,mode="display")
    lines=base.decode("cp1252").splitlines(keepends=True);idx=[i for i,x in enumerate(lines) if x.startswith(":"+str(meta["lx_new_global"])+"=V C ")]
    if len(idx)!=1:raise ValueError("LX-Anker nicht eindeutig.")
    i=idx[0];old=lines[i];lf="\r\n" if old.endswith("\r\n") else "\n" if old.endswith("\n") else ""
    lines[i]=":"+str(meta["lx_new_global"])+"=V C "+str(len(outer))+" 1 "+str(len(outer))+" '"+serial+"'"+lf
    data="".join(lines).encode("cp1252");lines[i]=old
    if "".join(lines).encode("cp1252")!=base:raise ValueError("Nicht örtliche Änderung.")
    a.kandidat.write_bytes(data)
    receipt={"schema":"APL_SPRACHPRUEFUNG_GESAMT_SPUR_V1","quelle":D,"basis":B,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False,"dateien":dateien,"funktionen":114,"belege":belege,"suite":"RunStage01Tests","spur":neben("spur"),"spurzuordnung":spuren,"instrumentierung_rueckvergleich":True,"beginn":neben("beginn"),"beginn_token":starttoken,"rueckkehr":neben("rueckkehr"),"rueckkehr_token":endtoken,"ec":neben("ec"),"et":neben("et"),"marke":a.marke,"marke_token":ende,"lx_zeichen":len(outer),"kandidat_sha256":sha(data),"urspruengliche_abnahmemarke_bytes":113,"abnahmemarke_erzeugt":False}
    a.nachweis.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def auswerten(nachweis,spur,ausgabe):
    m=json.loads(pathlib.Path(nachweis).read_text(encoding="utf-8-sig"))
    zeilen=pathlib.Path(spur).read_text(encoding="ascii").splitlines()
    zuordnung=m["spurzuordnung"]
    stapel=[];anzahl=0;werte={}
    for s in zeilen:
        if s.startswith("W "):
            schluessel,wert=s[2:].split("=",1)
            if schluessel in werte:raise ValueError("Doppelter Wertbeleg.")
            werte[schluessel]=wert.strip()
            anzahl+=1;continue
        teile=s.split()
        if len(teile)!=2 or teile[0] not in ("V","N") or teile[1] not in zuordnung:
            raise ValueError("Ungültiger Spurbeleg: "+s)
        if teile[0]=="V":stapel.append(teile[1])
        else:
            if not stapel or stapel[-1]!=teile[1]:raise ValueError("Spurfolge weicht ab: "+s)
            stapel.pop()
        anzahl+=1
    if not anzahl or not stapel:raise ValueError("Kein offener Fehlerpfad.")
    erwartet={
      "1 FORM":"6","1 RANG":"1","1 SKALAR":"0","1 VEKTOR":"1",
      "1 INHALT":"65286679584284972964194865805379907599 127720283375330263615328810127751035299 54364069496183805843611594721403108554 93072329024469476118876155742008280619 54867842942953573450868747713087920246 111207247632761530752404582123499651367",
      "2 FORM":"6","2 RANG":"1","2 SKALAR":"0","2 VEKTOR":"1","2 INHALT":"4 5 2 3 6 1"}
    vergleich={k:werte.get(k)==v for k,v in erwartet.items()}
    ergebnis={"historische_werte":erwartet,"native_werte":werte,"wertvergleich":vergleich,"alle_werte_gleich":all(vergleich.values()),"status":"FEHLERPFAD_ERFASST","stufe1":"NICHT_ABGENOMMEN","anzahl_spurzeilen":anzahl,"letzte_spurzeile":zeilen[-1],"offener_pfad":[zuordnung[n] for n in stapel],"letzte_offene_anweisung":zuordnung[stapel[-1]],"spur_sha256":sha(pathlib.Path(spur).read_bytes())}
    pathlib.Path(ausgabe).write_text(json.dumps(ergebnis,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(ergebnis,ensure_ascii=True))
if __name__=="__main__":
    import sys
    if len(sys.argv)==5 and sys.argv[1]=="auswerten":auswerten(*sys.argv[2:])
    else:haupt()
