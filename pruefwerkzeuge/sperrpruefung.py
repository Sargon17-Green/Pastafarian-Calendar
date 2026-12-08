#!/usr/bin/env python3
"""Isolierte Prüfung der Sprachkorrekturen L010/L011; keine Stufenabnahme."""
import hashlib,json,pathlib,subprocess,tempfile
B="e50ef6419853a851d2a4572ce215a51a85bfaa58"
C10="c199a30a735082b3965ec2ba247944de803fa1c4"
D10="4ced39f54fc19462a7d738c9764b25d62c80500b"
C11="b3a01f9400658b4f51edd0e9ebfcaaaacf9911ae"
D11="9ecad3b479b60500372180549fea72a31f619209"
HAUPT="b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
W=".github/workflows/canonical-names-lock.yml"
L="CANONICAL_NAMES_LOCK.sha256"
A="pruefwerkzeuge/ruhesperre.sha256"
S="pruefwerkzeuge/namenssperre.sh"
K="src/source_language_catalog.apl"
def git(*a):
    return subprocess.check_output(["git",*a],timeout=20)
def lade(ref,pfad,erwartet):
    b=git("show",ref+":"+pfad)
    if hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!=erwartet:
        raise ValueError("Git-Objekt weicht ab: "+pfad)
    return b
def fehlt(ref,pfad):
    return not git("ls-tree","-r","--name-only",ref,"--",pfad).strip()
def pruefe(katalog,sperre,befehl,modus):
    with tempfile.TemporaryDirectory(prefix="namenssperre-") as tmp:
        p=pathlib.Path(tmp)
        def g(*a):
            return subprocess.check_output(["git","-C",tmp,*a],stderr=subprocess.STDOUT,timeout=10)
        g("init","-q");g("config","user.name","Sprachprüfung");g("config","user.email","pruefung@example.invalid")
        f=p/K;f.parent.mkdir(parents=True);f.write_bytes(katalog)
        h=p/L;h.write_bytes(sperre)
        if modus=="falsches_objekt": f.write_bytes(katalog+b"\n")
        if modus=="fehlender_pfad": f.unlink()
        if modus=="grossbuchstaben": h.write_bytes(sperre.split(b"  ",1)[0].upper()+b"  "+K.encode()+b"\n")
        if modus=="kurzer_pruefwert": h.write_bytes(b"a"*63+b"  "+K.encode()+b"\n")
        if modus=="ungueltiges_zeichen": h.write_bytes(b"g"+b"a"*63+b"  "+K.encode()+b"\n")
        if modus=="leerzeile": h.write_bytes(b"\n"+sperre)
        if modus=="ohne_zeilenende": h.write_bytes(sperre.rstrip(b"\n"))
        if befehl[0]=="datei":
            s=p/S;s.parent.mkdir(parents=True);s.write_bytes(befehl[1]);cmd=["bash",S]
        else: cmd=["bash","-c",befehl[1].decode()]
        g("add",".");g("commit","-qm","Isolierte Prüfung")
        if modus=="falscher_arbeitsbaum": f.write_bytes(katalog+b"\n")
        if modus=="richtiger_arbeitsbaum_falsches_objekt":
            f.write_bytes(katalog+b"\n");g("add",K);g("commit","-qm","Abweichendes Prüfobjekt");f.write_bytes(katalog)
        r=subprocess.run(cmd,cwd=p,capture_output=True,timeout=10)
        return {"bestanden":r.returncode==0,"rueckgabe":r.returncode}
def haupt():
    if git("rev-parse","refs/remotes/origin/APL+Deutsch").decode().strip()!=HAUPT:
        raise ValueError("Hauptzweig geändert.")
    for a,b in zip([B,C10,D10,C11,D11],[C10,D10,C11,D11,"HEAD"]):
        git("merge-base","--is-ancestor",a,b)
    katalog=lade(B,K,"0f8e7594a00b7f2ad822335960d89af31ed6b620")
    sperre=lade(B,L,"92dc518b2ca1aa2a7cbcd659f37ddfcbb4d05805")
    if sperre!=hashlib.sha256(katalog).hexdigest().encode()+b"  "+K.encode()+b"\n":
        raise ValueError("Sperre weicht vom Katalog ab.")
    original=lade(B,W,"8f974318417d2edad529b72012529a5a8528d606")
    if not fehlt(C10,W) or not fehlt(C10,L) or lade(C10,A,"92dc518b2ca1aa2a7cbcd659f37ddfcbb4d05805")!=sperre:
        raise ValueError("Rücknahme der aktiven Sperre nicht vollständig.")
    alt=lade(C10,S,"7292c8c8e694e1d3dec8e11865e9a4678a70a757")
    if lade(D10,S,"7292c8c8e694e1d3dec8e11865e9a4678a70a757")!=alt:
        raise ValueError("Erneute Einrichtung verwendet alten Prüfpfad nicht.")
    for ref in (D10,C11,D11):
        if not fehlt(ref,A) or lade(ref,L,"92dc518b2ca1aa2a7cbcd659f37ddfcbb4d05805")!=sperre:
            raise ValueError("Aktive Sperre weicht ab.")
        if b"bash pruefwerkzeuge/namenssperre.sh" not in lade(ref,W,"f26a926b03863197fada7ae80d8204db5160da13"):
            raise ValueError("Prüfpfad nicht aktiv.")
    for ref in (C10,D10,C11,D11):
        if lade(ref,K,"0f8e7594a00b7f2ad822335960d89af31ed6b620")!=katalog: raise ValueError("Katalog geändert.")
    c=lade(C11,S,"9d340a959309f4b7e5274a91e0777bc443d85e73")
    d=lade(D11,S,"2277e712070ed51c3a9006ebe57795592738a95d")
    if b"pruefe_arbeitsbaum sperre" not in d or not d.startswith(c.removesuffix(b"pruefe_arbeitsbaum CANONICAL_NAMES_LOCK.sha256\n")):
        raise ValueError("Alter Arbeitsbaumprüfer wird nicht weiterverwendet.")
    original_cmd=b"\n".join(s[10:] for s in original.split(b"        run: |\n",1)[1].splitlines())+b"\n"
    alt_cmd=b"sha256sum --check --strict CANONICAL_NAMES_LOCK.sha256"
    befehle={"B":("direkt",original_cmd),"Historisch":("direkt",alt_cmd),"D010":("datei",alt),"C011":("datei",c),"D011":("datei",d)}
    modi=["richtig","falsches_objekt","falscher_arbeitsbaum","richtiger_arbeitsbaum_falsches_objekt","fehlender_pfad","grossbuchstaben","kurzer_pruefwert","ungueltiges_zeichen","leerzeile","ohne_zeilenende"]
    matrix={s:{m:pruefe(katalog,sperre,cmd,m) for m in modi} for s,cmd in befehle.items()}
    werte=lambda s:[matrix[s][m]["bestanden"] for m in modi]
    if werte("B")[:5]!=[True,False,True,False,False] or werte("Historisch")[:5]!=[True,False,False,True,False]: raise ValueError("Vergleichsgrundlage weicht ab.")
    if werte("D010")!=werte("B") or werte("D011")!=werte("B") or werte("C011")!=werte("Historisch"): raise ValueError("Verhaltensgleichheit fehlt.")
    ergebnis={"status":"TEILPRUEFUNG_BESTANDEN","stufe1":"NICHT_ABGENOMMEN","zustandspruefung_C010":"AKTIVE_SPERRE_ENTFERNT","quellen":[B,C10,D10,C11,D11],"katalog_sha256":hashlib.sha256(katalog).hexdigest(),"matrix":matrix,"anzahl":len(modi)*len(befehle),"bekannte_altlast_ohne_zeilenende":werte("B")[-1]}
    pathlib.Path("sperrnachweis.json").write_text(json.dumps(ergebnis,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(ergebnis,ensure_ascii=False))
if __name__=="__main__": haupt()
