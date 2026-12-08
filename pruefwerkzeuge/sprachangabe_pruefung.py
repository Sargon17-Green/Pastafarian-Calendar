#!/usr/bin/env python3
"""Isolierte Sprachprüfung L012/L014 und Rückgabewertprüfung L011."""
import hashlib,json,pathlib,re,subprocess,tempfile
from sperrpruefung import pruefe
B="9ecad3b479b60500372180549fea72a31f619209"
C12="3774314d112c8202661a73a2db93b52bc104fd5a"
D12="962e8408659c3fed168d6190bfd612bf473011b6"
C14="1570718aaefd8b047e7d58e76c646abe0e21f205"
D14="63977f4a220a156330c00cfd06be357ae7ed0a52"
D="1c8c708c0f0086d13c223be9ca635c3fb295b374"
HAUPT="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
M="DEVELOPMENT_STAGE.md"
O="src/normative_oracle.apl"
A="docs/ARCHITEKTUR.md"
R="pruefwerkzeuge/sprachangabe_zuruecknehmen.sh"
N="pruefwerkzeuge/sprachangabe_erneuern.sh"
S="pruefwerkzeuge/namenssperre.sh"
W=".github/workflows/canonical-names-lock.yml"
def git(*a): return subprocess.check_output(["git",*a],timeout=20)
def lade(ref,pfad,h):
    b=git("show",ref+":"+pfad)
    if hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!=h: raise ValueError("Quellobjekt weicht ab: "+pfad)
    return b
def text(ref,pfad,h): return lade(ref,pfad,h).decode("utf-8")
def haupt():
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=HAUPT: raise ValueError("Hauptzweig geändert.")
    for a,b,pfade in [(B,C12,[M,R]),(C12,D12,[M,N]),(D12,C14,[O,A]),(C14,D14,[A]),(D14,D,[S])]:
        if git("rev-parse",b+"^").decode().strip()!=a or sorted(git("diff","--name-only",a,b).decode().splitlines())!=sorted(pfade):
            raise ValueError("Änderungsumfang weicht ab.")
    git("merge-base","--is-ancestor",D,"HEAD")
    m=lade(B,M,"618943f170941e02934b910f31773be664e0c810")
    c=lade(C12,M,"c0dee0f735ea9f668eebd30626d48a4174ebf105")
    d=lade(D12,M,"4732712f1f7978162cf9d19980b608405c7a60b0")
    r=lade(C12,R,"4a2e8d131e7c5631f62fd194c92dc444d0d7da70")
    n=lade(D12,N,"918e274d3600b18b230e799b9043729e6f627a0d")
    alt=[x for x in m.splitlines(keepends=True) if x.startswith(b"NATURAL_LANGUAGE=")]
    if len(alt)!=1 or m.replace(alt[0],b"",1)!=c or d.replace(b"NATURAL_LANGUAGE=Deutsch\n",alt[0],1)!=m:
        raise ValueError("Metadaten-Rückvergleich fehlgeschlagen.")
    if b"sprachangabe_zuruecknehmen.sh" not in n: raise ValueError("Rücknahmepfad fehlt.")
    belege={}
    with tempfile.TemporaryDirectory(prefix="sprachangabe-") as tmp:
        p=pathlib.Path(tmp)
        for rel,inhalt in [(R,r),(N,n)]:
            f=p/rel; f.parent.mkdir(exist_ok=True);f.write_bytes(inhalt)
        for name,skript,inhalt,erwartet in [
            ("ruecknahme",R,m,c),("erneut_aus_alt",N,m,d),("erneut_aus_ruecknahme",N,c,d),("erneut_wiederholt",N,d,d),
            ("andere_zeile_erhalten",N,c+b"PRUEFANGABE=unveraendert\n",d+b"PRUEFANGABE=unveraendert\n"),
            ("doppelte_sprache",R,m+b"NATURAL_LANGUAGE=Deutsch\n",None),
            ("fehlender_anker",N,m.replace(b"PROGRAMMING_LANGUAGE=APL\n",b""),None),
            ("doppelter_anker",N,m+b"PROGRAMMING_LANGUAGE=APL\n",None)]:
            f=p/"eingabe";f.write_bytes(inhalt)
            ergebnis=subprocess.run(["bash",str(p/skript),str(f)],capture_output=True,timeout=5)
            if (ergebnis.returncode==0 and ergebnis.stdout==erwartet) if erwartet is not None else (ergebnis.returncode!=0):
                belege[name]=ergebnis.returncode
            else: raise ValueError("Metadatenprüfung fehlgeschlagen: "+name)
    o=text(B,O,"e7608014437d4cb25893d1ec787dcccd704081d6")
    h=text("f118b4aeed080d76b2de655e290ff53c86329b24",O,"d1dd480d9a5122df2d77eba92b6ce246f5a88c91")
    oc=text(C14,O,"c9fc347a73e40a3ed474b9c59ebfdcd516197047")
    od=text(D14,O,"c9fc347a73e40a3ed474b9c59ebfdcd516197047")
    altzeilen=[x for x in o.splitlines(keepends=True) if re.match(r"^\s+⍝ (OPTIMIZATION|EQUIVALENCE|EDGE CASES|WHY SAFE):",x)]
    alttext="".join(altzeilen)
    verweis="  ⍝ Sprachprüfung: Die Begründung dieser Begrenzung steht im Abschnitt „Begründung der Torbegrenzung“ in docs/ARCHITEKTUR.md.\n"
    if len(altzeilen)!=4 or h.count(alttext)!=1 or o.count(alttext)!=1 or oc!=o.replace(alttext,verweis) or od!=oc:
        raise ValueError("Überlieferte Kommentare weichen ab.")
    code=lambda s:"".join(x for x in s.splitlines(keepends=True) if not x.lstrip().startswith("⍝"))
    if code(o)!=code(od): raise ValueError("Rechenanweisungen geändert.")
    a=text(B,A,"1febd95eccefe2cbf61e15d123ea75448a030d79")
    ac=text(C14,A,"f4afd87cb38b8f4253f48df2a271b23f43b69f1b")
    ad=text(D14,A,"31c6dd1ccfc91f78ed85e31f68f564a7ed77b9a5")
    if not ac.startswith(a) or not ad.startswith(ac) or "d1dd480d9a5122df2d77eba92b6ce246f5a88c91" not in ac:
        raise ValueError("Dokumentationsspur fehlt.")
    neuteil=ad[len(ac):]
    for titel in ("Optimierung","Gleichwertigkeit","Randfälle","Sicherheit der Begrenzung"):
        if neuteil.count("**"+titel+":**")!=1: raise ValueError("Begründung unvollständig.")
    if not all(x in neuteil for x in ("c±5778","c−5778","c+5778","Reihenfolge und Rang","offene linke Jahresgrenze")):
        raise ValueError("Grenzfallbegründung unvollständig.")
    old=lade("e50ef6419853a851d2a4572ce215a51a85bfaa58",W,"8f974318417d2edad529b72012529a5a8528d606")
    script=lade(D,S,"c196bf247f5b84a594aa676b3dcee37a616993d8")
    kat=lade(D,"src/source_language_catalog.apl","0f8e7594a00b7f2ad822335960d89af31ed6b620")
    sperre=lade(D,"CANONICAL_NAMES_LOCK.sha256","92dc518b2ca1aa2a7cbcd659f37ddfcbb4d05805")
    cmd=b"\n".join(x[10:] for x in old.split(b"        run: |\n",1)[1].splitlines())+b"\n"
    modi=["richtig","falsches_objekt","falscher_arbeitsbaum","richtiger_arbeitsbaum_falsches_objekt","fehlender_pfad","grossbuchstaben","kurzer_pruefwert","ungueltiges_zeichen","leerzeile","ohne_zeilenende"]
    matrix={m:{"basis":pruefe(kat,sperre,("direkt",cmd),m),"neu":pruefe(kat,sperre,("datei",script),m)} for m in modi}
    if any(v["basis"]!=v["neu"] for v in matrix.values()) or matrix["fehlender_pfad"]["neu"]["rueckgabe"]!=128:
        raise ValueError("Rückgabewerte weichen ab.")
    w=text(D,W,"f26a926b03863197fada7ae80d8204db5160da13")
    if not all(x in w for x in ("name: Sperre der kanonischen Namen","  verify:","name: Sperre der kanonischen Namen prüfen","run: bash pruefwerkzeuge/namenssperre.sh")):
        raise ValueError("Prüfpfad weicht ab.")
    ergebnis={"status":"TEILPRUEFUNG_BESTANDEN","stufe1":"NICHT_ABGENOMMEN","quelle":D,"metadaten":belege,"kommentare":{"historisch":4,"verweis":1,"gleichheit_rechenanweisungen":True,"sha256_rechenanweisungen":hashlib.sha256(code(o).encode()).hexdigest(),"deutsche_abschnitte":4},"sperrvergleich":matrix,"externe_verbraucher":"NICHT_BESTAETIGT"}
    pathlib.Path("sprachpruefung.json").write_text(json.dumps(ergebnis,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(ergebnis,ensure_ascii=False))
if __name__=="__main__": haupt()
