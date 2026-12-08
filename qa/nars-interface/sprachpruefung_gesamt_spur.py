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
def _singleton_boolean_shim(name: str, target: str) -> tuple[str, ...]:
    # NARS monadic disclose is Mix, not First. Reject all but the
    # observed simple singleton Boolean vector, including nested values.
    return (
        f"z←{name} ctx;raw",
        f"  raw←{target} ctx",
        "  :If 1≠≢⍴raw",
        "      ⎕ERROR 'QA: Bool Rang'",
        "  :EndIf",
        "  :If ~(,1)≡⍴raw",
        "      ⎕ERROR 'QA: Bool Form'",
        "  :EndIf",
        "  :If 110≠⎕DR raw",
        "      ⎕ERROR 'QA: Bool Typ'",
        "  :EndIf",
        "  :If ~∧/raw∊0 1",
        "      ⎕ERROR 'QA: Bool Wert'",
        "  :EndIf",
        "  z←↑raw",
        "  :If (0≠≢⍴z)∨110≠⎕DR z",
        "      ⎕ERROR 'QA: Bool Skalar'",
        "  :EndIf",
        "  :If ~(,z)≡raw",
        "      ⎕ERROR 'QA: Bool Identitaet'",
        "  :EndIf",
    )

PENDING_SHIM_LINES = _singleton_boolean_shim("QAS01PendingScalarIsEmpty", "MonsterBasePendingIsEmpty")
ROLLBACK_SHIM_LINES = _singleton_boolean_shim("QAS01RollbackScalarIsEmpty", "MonsterBaseRollbackIsEmpty")

def haupt():
    p=argparse.ArgumentParser()
    for n in ("quelle","kandidat","nachweis"): p.add_argument("--"+n,type=pathlib.Path,required=True)
    p.add_argument("--marke",required=True)
    p.add_argument("--zustand",choices=["B","D"],required=True)
    a=p.parse_args()
    quelle=B if a.zustand=="B" else D
    anzahl=95 if a.zustand=="B" else 114
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=B: raise ValueError("Hauptzweig geändert.")
    git("merge-base","--is-ancestor",B,D);git("merge-base","--is-ancestor",D,"HEAD")
    if len(git("rev-list","--ancestry-path",B+".."+D).splitlines())!=21: raise ValueError("Kandidatengeschichte weicht ab.")
    alt={};neu={};dateien=[];quellbloecke={};altbloecke={}
    for pfad,h1,h2,c1,c2 in DATEIEN:
        vorher=parse_function_blocks(laden(B,pfad,h1),pfad);nachher=parse_function_blocks(laden(D,pfad,h2),pfad)
        if len(vorher)!=c1 or len(nachher)!=c2: raise ValueError("Dateiinventar weicht ab.")
        for block in vorher:
            if block["name"] in alt: raise ValueError("Doppelter Name.")
            alt[block["name"]]=fx_definition_lines(block)
            altbloecke[block["name"]]=block
        for block in nachher:
            if block["name"] in neu: raise ValueError("Doppelter Name.")
            neu[block["name"]]=fx_definition_lines(block)
            quellbloecke[block["name"]]=block
        dateien.append({"pfad":pfad,"objekt":h1 if a.zustand=="B" else h2,"anzahl":c1 if a.zustand=="B" else c2})
    if len(alt)!=95 or len(neu)!=114 or set(alt)-set(neu) or set(neu)-set(alt)!=NEU or {n for n in alt if alt[n]!=neu[n]}!=GEAENDERT: raise ValueError("Funktionsinventar weicht ab.")
    pfad=pathlib.PureWindowsPath(a.marke)
    def neben(n):return str(pfad.with_name(pfad.stem+"_"+n+".txt"))
    if a.zustand=="B":
        neu=dict(alt);quellbloecke=altbloecke
    namen=list(neu)
    teile=[];belege=[];spuren={}
    # Paarprüfung: gleicher Diagnosepfad für Ausgangsstand und Sprachkandidat.
    # Alle Zeilenkennungen beziehen sich auf D; bei B beträgt der Versatz 74.
    # Zehn Prüf-Aliasse und drei bewachte Jahresauswahlen nur im Prüfobjekt.
    for name in ("RunStage01Tests","RunStage01OwnershipTests","RunStage01OracleStateTests","RunStage01YearTests"):
        original=neu[name]
        geaendert=[original[0]]
        ersetzungen={}
        if name in ("RunStage01OwnershipTests","RunStage01OracleStateTests","RunStage01YearTests") and original!=alt[name]:
            raise ValueError("Historischer Besitztest weicht ab.")
        for i,s in enumerate(original[1:],1):
            nummer=quellbloecke[name]["start_line"]+i+(74 if a.zustand=="B" else 0)
            t=s.strip()
            anker=None
            ersatz=None
            if name=="RunStage01Tests" and nummer in (389,390):
                anker=f"AssertEqual (⊂6) (⊂⍴⊃s1[{nummer-388}])"
                ersatz=anker.replace("(⊂6)","(⊂,6)")
            elif name=="RunStage01OwnershipTests" and nummer==113:
                anker="AssertEqual (⊂2) (⊂⍴MonsterBaseSemanticState ctxB0)"
                ersatz=anker.replace("(⊂2)","(⊂,2)")
            elif name=="RunStage01OwnershipTests" and nummer in (133,134,147,148,153,154):
                funktion="MonsterBasePendingIsEmpty" if nummer in (133,147,153) else "MonsterBaseRollbackIsEmpty"
                kontext="a3" if nummer in (133,134) else ("r2" if nummer in (147,148) else "retryBase")
                anker=f"AssertTrue (⊂{funktion} {kontext})"
                wrapper="QAS01PendingScalarIsEmpty" if nummer in (133,147,153) else "QAS01RollbackScalarIsEmpty"
                alt_nr=nummer-74
                wert=f"QAS01D{alt_nr}Value"; args=f"QAS01D{alt_nr}Args"
                import re
                match=re.fullmatch(r"\s*AssertTrue \(⊂"+re.escape(funktion)+r" "+kontext+r"\) \(⊂('(?:[^']|'')*')\)",s)
                if match is None:raise ValueError("Argumentanker weicht ab.")
                label=match.group(1)
                ersatz=None
            elif name=="RunStage01OracleStateTests" and nummer==204:
                anker="AssertTrue (⊂2=⍴sauceB)"
                import re
                match=re.fullmatch(r"\s*AssertTrue \(⊂2=⍴sauceB\) \(⊂('(?:[^']|'')*')\)",s)
                if match is None:raise ValueError("Sauce-Prüfanker weicht ab.")
                label=match.group(1)
            if anker is not None:
                if s.count(anker)!=1:raise ValueError("Prüfanker weicht ab.")
                if nummer in (133,134,147,148,153,154):
                    neuzeile=f"  {wert}←{wrapper} {kontext} ⋄ {args}←(,⊂{wert}),(,⊂{label}) ⋄ AssertTrue {args}"
                elif nummer==204:
                    neuzeile=f"  QASprachSauceWert←QASprachSauceSkalar sauceB ⋄ QASprachSauceArgs←(,⊂QASprachSauceWert),(,⊂{label}) ⋄ AssertTrue QASprachSauceArgs"
                else:
                    neuzeile=s.replace(anker,ersatz)
                ersetzungen[neuzeile]=s
                geaendert.append(neuzeile)
            elif (name=="RunStage01Tests" and nummer in (397,398,399,401)) or (name=="RunStage01YearTests" and t and not t.startswith("⍝")):
                if not t or t.startswith(":") or t.startswith("⍝"):raise ValueError("Spuranker weicht ab.")
                spuren[str(nummer)]={"funktion":name,"zeile":nummer,"bis_zeile":nummer,"anweisung":s,"art":"anweisung"}
                geaendert.append(f"  QASprachSpur 'V {nummer}'")
                if name=="RunStage01YearTests" and nummer in (222,228,231,237):
                    feld={222:"anchor",228:"anchorAgain",231:"nextYear",237:"previousYear"}[nummer]
                    geaendert += [f"  QASprachSpur 'W L{nummer}_WERT=',⍕{feld}",f"  QASprachSpur 'W L{nummer}_FORM=',⍕⍴{feld}"]
                if name=="RunStage01YearTests" and nummer in (223,225,234,240):
                    ausdruck={223:"(anchor[4]<FOUNDATION_DAY)∧FOUNDATION_DAY≤anchor[5]",225:"YearBoundsValid (anchor[3]-anchor[2]) anchorLength",234:"YearBoundsValid (nextYear[3]-nextYear[2]) nextLength",240:"YearBoundsValid (previousYear[3]-previousYear[2]) previousLength"}[nummer]
                    geaendert += [f"  QASprachSpur 'W L{nummer}_WERT=',⍕{ausdruck}",f"  QASprachSpur 'W L{nummer}_RANG=',⍕≢⍴{ausdruck}"]
                    if nummer in (225,234,240):
                        feld={225:"anchor",234:"nextYear",240:"previousYear"}[nummer]
                        geaendert += [f"  QASprachSpur 'W L{nummer}_TYP=',⍕⎕DR {ausdruck}",
                                      f"  QASprachSpur 'W L{nummer}_TIEFE=',⍕≡{ausdruck}",
                                      f"  QASprachSpur 'W L{nummer}_JAHR_TYP=',⍕⎕DR {feld}",
                                      f"  QASprachSpur 'W L{nummer}_JAHR_TIEFE=',⍕≡{feld}"]
                geaendert += [s,f"  QASprachSpur 'N {nummer}'"]
            else:
                geaendert.append(s)
        if len(ersetzungen)!=({"RunStage01Tests":2,"RunStage01OwnershipTests":7,"RunStage01OracleStateTests":1,"RunStage01YearTests":0}[name]) or [ersetzungen.get(s,s) for s in geaendert if not s.strip().startswith("QASprachSpur '")]!=original:
            raise ValueError("Rückvergleich der Prüf-Aliasse fehlgeschlagen.")
        neu[name]=geaendert
    if sorted(map(int,spuren))!=[220,221,222,223,224,225,226,227,228,230,231,232,233,234,236,237,238,239,240,241,242,397,398,399,401]:
        raise ValueError("Anweisungsinventar weicht ab.")
    # Year5000: abgeschlossene Schleifen als Gruppen, keine Spur pro Iteration.
    name="Year5000"
    original=neu[name]
    def rechenzeilen(lines):
        return [s for s in lines if s.strip() and not s.lstrip().startswith("⍝")]
    if rechenzeilen(original)!=rechenzeilen(alt[name]):
        raise ValueError("Rechenanweisungen der Jahresauswahl weichen ab.")
    # Gemeinsame Kennungen sind die Zeilen des Kandidaten D.
    abschnitte=[
        (578,"EnsureGatesCover (c-YEAR_MAX_DAYS) (c+YEAR_MAX_DAYS)",None,["'W L578_ANZAHL=',⍕≢,GATE_INDEX"]),
        (579,"sortedIdx←GATE_INDEX[⍋GATE_INDEX]",None,[]),
        (581,"localIdx←⍬",None,[]),
        (582,":For a :In ⍳⍴sortedIdx",":EndFor",["'W L582_ANZAHL=',⍕≢,localIdx"]),
        (589,"sortedIdx←localIdx",None,[]),
        (590,"candidates←0 4⍴0x",None,[]),
        (591,":For a :In ⍳⍴sortedIdx",":EndFor",["'W L591_FORM=',⍕⍴candidates"]),
        (602,"candidates←SortYear5000 candidates",None,[]),
        (603,"r←c Sauce c",None,[]),
        (604,"stream←r AskBowl 1 SEAL_YEAR_5000",None,[]),
        (605,"rank←stream ChooseRank 1↑⍴candidates",None,["'W L605_RANG=',⍕rank","'W L605_FORM=',⍕⍴rank","'W L605_DIM=',⍕≢⍴rank","'W L605_TYP=',⍕⎕DR rank","'W L605_MATRIXFORM=',⍕⍴candidates","'W L605_MATRIXTYP=',⍕⎕DR candidates"]),
        (606,"chosen←candidates[rank;]",None,["'W L606_FORM=',⍕⍴chosen","'W L606_RANG=',⍕≢⍴chosen","'W L606_TYP=',⍕⎕DR chosen","'W L606_WERTE=',⍕,chosen","'W L606_SKALARINDEX_FORM=',⍕⍴candidates[↑rank;]"]),
        (607,"z←5000x chosen[1] chosen[2] (GateGet chosen[1]) (GateGet chosen[2])",None,["'W L607_WERT=',⍕z"])]
    geaendert=[original[0]]
    zeilenalias={}
    cursor=1
    for nummer,anker,ende,werte in abschnitte:
        while cursor<len(original) and (not original[cursor].strip() or original[cursor].lstrip().startswith("⍝")):
            geaendert.append(original[cursor]);cursor+=1
        if cursor>=len(original) or original[cursor].strip()!=anker:
            raise ValueError("Jahresanker weicht ab: "+str(nummer))
        erster=cursor
        if ende:
            tiefe=0
            while cursor<len(original):
                t=original[cursor].strip()
                if t.startswith(":For "):tiefe+=1
                if t==":EndFor":
                    tiefe-=1
                    if tiefe==0:break
                cursor+=1
            if cursor>=len(original) or original[cursor].strip()!=ende:raise ValueError("Schleifenende fehlt.")
        letzter=cursor
        s=original[erster:letzter+1]
        spuren[str(nummer)]={"funktion":name,"zeile":nummer,"bis_zeile":nummer+letzter-erster,"anweisung":"\n".join(s),"art":"schleife" if ende else "anweisung","quellzeile":quellbloecke[name]["start_line"]+erster}
        if nummer==606:
            if len(s)!=1 or s[0].strip()!="chosen←candidates[rank;]":raise ValueError("Auswahlanker weicht ab.")
            altzeile=s[0]
            neuzeile="  chosen←rank QASprachZeilenwahl candidates"
            zeilenalias[neuzeile]=altzeile
            s=[neuzeile]
        geaendert += [f"  QASprachSpur 'V {nummer}'"]+s+[f"  QASprachSpur 'N {nummer}'"]
        if werte:
            messnummer=1000+nummer
            spuren[str(messnummer)]={"funktion":name,"zeile":nummer,"bis_zeile":nummer+letzter-erster,"anweisung":"Messung nach abgeschlossener Anweisung","art":"messung"}
            geaendert += [f"  QASprachSpur 'V {messnummer}'"]+["  QASprachSpur "+w for w in werte]+[f"  QASprachSpur 'N {messnummer}'"]
        cursor=letzter+1
    geaendert+=original[cursor:]
    if any(s.strip() and not s.lstrip().startswith("⍝") for s in original[cursor:]) or len(zeilenalias)!=1 or [zeilenalias.get(s,s) for s in geaendert if not s.strip().startswith("QASprachSpur '")]!=original:
        raise ValueError("Jahres-Rückvergleich fehlgeschlagen.")
    neu[name]=geaendert
    # Vorwärtsjahr bereits belegt; Rückwärtsjahr zeigt dieselbe Formstörung.
    # Beide Änderungen gelten ausschließlich den Diagnosekopien.
    for name in ("NextYear","PreviousYear"):
        original=neu[name]
        if original!=alt[name]:raise ValueError("Nachbarjahrfunktion weicht ab.")
        anker="  chosen←candidates[rank;1]"
        ersatz="  chosen←rank QASprachGatewahl candidates"
        if original.count(anker)!=1:raise ValueError("Gatewahlanker weicht ab.")
        geaendert=[ersatz if s==anker else s for s in original]
        if [anker if s==ersatz else s for s in geaendert]!=original:raise ValueError("Gatewahl-Rückvergleich fehlgeschlagen.")
        neu[name]=geaendert
    if not spuren:raise ValueError("Leere Ablaufspur.")
    # Jede Funktion wird genau einmal mit unverändertem Quellblock importiert.
    # Einzelne große Testdefinitionen werden in einem eigenen kontrollierten Ausdruck geladen.
    for start in range(0,len(namen)):
        n=namen[start];k=start+1
        token=f"SPRACHPRUEFUNG_IMPORT|QUELLE={quelle}|NACH={k:03d}|NAME={n}"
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
    starttoken="SPRACHPRUEFUNG_SUITE_BEGINN|QUELLE="+quelle
    endtoken="SPRACHPRUEFUNG_SUITE_RUECKKEHR|QUELLE="+quelle
    ende="SPRACHPRUEFUNG_GESAMT_BELEGE_ERFASST|QUELLE="+quelle+"|STUFE1=NICHT_ABGENOMMEN"
    # Ausschließlich Diagnosekopie; kein Abnahmetoken.
    teile.append("QASprachSpurTie←(⎕UCS "+_codes(neben("spur"))+") ⎕NCREATE 0 ⋄ ⎕FX "+_nested_fx_expression(["z←QASprachSpur wert;ungenutzt","  ungenutzt←(wert,⎕UCS 10) ⎕NAPPEND QASprachSpurTie","  z←1"]))
    # Historische Helfer wortgleich, getrennt vom Inventar der 114 Quellfunktionen.
    sauce=list(_singleton_boolean_shim("QASprachSauceSkalar","MonsterBasePendingIsEmpty"))
    if sauce[1]!="  raw←MonsterBasePendingIsEmpty ctx":raise ValueError("Helferanker weicht ab.")
    sauce[1]="  raw←2=⍴ctx"
    zeilenwahl=[
        "z←rang QASprachZeilenwahl matrix;alt;skalar",
        "  :If ~(,1)≡⍴rang",
        "      ⎕ERROR 'Prüfung: Rangform'",
        "  :EndIf",
        "  :If 2≠≢⍴matrix",
        "      ⎕ERROR 'Prüfung: Matrixrang'",
        "  :EndIf",
        "  skalar←↑rang",
        "  :If (0≠≢⍴skalar)∨~(,skalar)≡rang",
        "      ⎕ERROR 'Prüfung: Rangidentität'",
        "  :EndIf",
        "  :If (skalar<1)∨skalar>↑⍴matrix",
        "      ⎕ERROR 'Prüfung: Ranggrenze'",
        "  :EndIf",
        "  alt←matrix[rang;]",
        "  :If ~1 4≡⍴alt",
        "      ⎕ERROR 'Prüfung: alte Zeilenform'",
        "  :EndIf",
        "  z←matrix[skalar;]",
        "  :If ~(,4)≡⍴z",
        "      ⎕ERROR 'Prüfung: neue Zeilenform'",
        "  :EndIf",
        "  :If ~(,alt)≡,z",
        "      ⎕ERROR 'Prüfung: Zeilenwerte'",
        "  :EndIf",
        "  QASprachSpur 'W ZEILENIDENTITAET=1'",
    ]
    gatewahl=[
        "z←rang QASprachGatewahl matrix;alt;skalar",
        "  :If ~(,1)≡⍴rang",
        "      ⎕ERROR 'Prüfung: Gate-Rangform'",
        "  :EndIf",
        "  :If 2≠≢⍴matrix",
        "      ⎕ERROR 'Prüfung: Gate-Matrixrang'",
        "  :EndIf",
        "  skalar←↑rang",
        "  :If (0≠≢⍴skalar)∨~(,skalar)≡rang",
        "      ⎕ERROR 'Prüfung: Gate-Rangidentität'",
        "  :EndIf",
        "  :If (skalar<1)∨skalar>↑⍴matrix",
        "      ⎕ERROR 'Prüfung: Gate-Ranggrenze'",
        "  :EndIf",
        "  alt←matrix[rang;1]",
        "  QASprachSpur 'W GATEWAHL_ALT_FORM=',⍕⍴alt",
        "  QASprachSpur 'W GATEWAHL_ALT_TYP=',⍕⎕DR alt",
        "  :If ~(,1)≡⍴alt",
        "      ⎕ERROR 'Prüfung: alter Gatewert'",
        "  :EndIf",
        "  z←matrix[skalar;1]",
        "  :If (0≠≢⍴z)∨~(,z)≡,alt",
        "      ⎕ERROR 'Prüfung: Gatewertidentität'",
        "  :EndIf",
        "  QASprachSpur 'W GATEWAHL_NEU_TYP=',⍕⎕DR z",
        "  QASprachSpur 'W GATEWAHL_WERT=',⍕z",
        "  QASprachSpur 'W GATEWAHL_IDENTITAET=1'",
    ]
    for definition in (PENDING_SHIM_LINES,ROLLBACK_SHIM_LINES,sauce,zeilenwahl,gatewahl):
        teile.append("⎕FX "+_nested_fx_expression(definition))
    test=f"{anzahl} QASprachZaehler 0 ⋄ "+schreib(starttoken,neben("beginn"))+" ⋄ RunStage01Tests ⋄ "+schreib(endtoken,neben("rueckkehr"))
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
    receipt={"schema":"APL_SPRACHPRUEFUNG_GESAMT_SPUR_V1","quelle":quelle,"zustand":a.zustand,"basis":B,"stufe1":"NICHT_ABGENOMMEN","native_ausgefuehrt":False,"dateien":dateien,"funktionen":anzahl,"belege":belege,"suite":"RunStage01Tests","spur":neben("spur"),"spurzuordnung":spuren,"instrumentierung_rueckvergleich":True,"beginn":neben("beginn"),"beginn_token":starttoken,"rueckkehr":neben("rueckkehr"),"rueckkehr_token":endtoken,"ec":neben("ec"),"et":neben("et"),"marke":a.marke,"marke_token":ende,"lx_zeichen":len(outer),"kandidat_sha256":sha(data),"urspruengliche_abnahmemarke_bytes":113,"abnahmemarke_erzeugt":False}
    a.nachweis.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def auswerten(nachweis,spur,ausgabe,ec):
    m=json.loads(pathlib.Path(nachweis).read_text(encoding="utf-8-sig"))
    roh=pathlib.Path(spur).read_bytes()
    # NARS schreibt das negative Vorzeichen als 0xAF. Alle anderen
    # nicht-ASCII-Bytes bleiben unzulässig; der Rohbeleg bleibt unverändert.
    if any(b>127 and b!=0xAF for b in roh):raise ValueError("Unbekannte Spurzeichen.")
    zeilen=roh.decode("latin-1").splitlines()
    zuordnung=m["spurzuordnung"]
    stapel=[];anzahl=0;werte={}
    for s in zeilen:
        if s.startswith("W "):
            schluessel,wert=s[2:].split("=",1)
            basis=schluessel;folge=1
            while schluessel in werte:
                folge+=1;schluessel=basis+"#"+str(folge)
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
    if not anzahl or (ec=="0" and not stapel) or (ec in ("1","2") and stapel) or ec not in ("0","1","2"):raise ValueError("Spur und Rückgabeklasse weichen ab.")
    # Die beiden Läufe werden anhand ihrer unveränderten Rohbelege verglichen.
    erwartet={}
    vergleich={k:werte.get(k)==v for k,v in erwartet.items()}
    ergebnis={"vergleich_mit_vorherigem_kandidaten":erwartet,"native_werte":werte,"wertvergleich":vergleich,"alle_werte_gleich":all(vergleich.values()) if erwartet else None,"status":"FEHLERPFAD_ERFASST" if ec=="0" else "RUECKKEHR_ERFASST","stufe1":"NICHT_ABGENOMMEN","anzahl_spurzeilen":anzahl,"letzte_spurzeile":zeilen[-1],"offener_pfad":[zuordnung[n] for n in stapel],"letzte_offene_anweisung":zuordnung[stapel[-1]] if stapel else None,"spur_sha256":sha(pathlib.Path(spur).read_bytes())}
    pathlib.Path(ausgabe).write_text(json.dumps(ergebnis,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(ergebnis,ensure_ascii=True))
if __name__=="__main__":
    import sys
    if len(sys.argv)==6 and sys.argv[1]=="auswerten":auswerten(*sys.argv[2:])
    else:haupt()
