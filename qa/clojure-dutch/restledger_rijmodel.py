#!/usr/bin/env python3
"""Los rekenorakel. Geen dispatcher, productietarief, Native- of datumproef.
Gebruik met Python 3.11+ op Linux en drie originele ZIP's als <artefact-ID>.zip.
"""
import hashlib
import json
import math
import resource
import sys
import time
import zipfile
from collections import Counter
from itertools import accumulate, product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Validatie vereist, gebruik geen -O")
sys.set_int_max_str_digits(25000)
PROJECT = "PC-BRANCH-CLOJURE-DUTCH"
# artefact, ZIP, ingang, orakel, prefix, oude groepskosten, laatste maand, dag, woordbreedte
PIN = {
    520: (15427597263, "d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d",
          "3c23ca964deaf3986f4a00fae711c3cb1281800902456bb132ebc700ad81259a",
          "b34fba84efcd44e5597309cb4ff32f01b0d623142170e2e9eed77df592deab47",
          "65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b", 5218257, 10, 18, 85722),
    2122: (16382161237, "73a88f62c500343516b8adfa01ff29440b3df3f1ec409b13c69d030d2ffc803b",
           "f1c61c5f3b779e3a44ac3ed4d7f062f7635b25d6519fa8e4a67adce7b870ad05",
           "3a7cb18d08b40ee0e1616a84731a63adee1cd18187c83a8b5a4382223bde7823",
           "7d6f42ab49adcad39e8c24405d2e5c2ed01bbd03d4dfe5dcd136cd8916b4b243", 13056276, 33, 68, 22470),
    3332: (16498357742, "7dd83af3e045ef47dba0607cad4f56de53829cb8f320de7479a1380cbf9bc3a5",
           "dd4c027a3bfb830e9da981519fc0d3ccac51b61d2ae46982e68d56a2570a9705",
           "f9f3c9f073de6f72600ccf935f5d05e6b1cea857e67f490dfa1b0188fb59a913",
           "1ac0ecade1ffc8a722df5307ecf4836bd3a511db60aca4678035c31148d02d37", 8579804, 17, 110, 88866)
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def hashgetal(n):
    return sha(str(n).encode("ascii"))

class Weigering(Exception):
    pass

def exact(x, y):
    q, r = divmod(x, y)
    assert not r
    return q

def schaal(x, t, n):
    g = math.gcd(t, n)
    return exact(x, n // g) * (t // g)

class Rijen:
    """Eén gedeeld werkgebied en een blijvende smalle bovenrand per rij."""
    def __init__(self, profiel, breedte, band=None):
        self.p = tuple(profiel)
        m = len(self.p)
        if not (2 <= m <= 47 and all(type(k) is int and 2 <= k <= 123 for k in self.p)):
            raise Weigering("profiel")
        n = sum(self.p)
        if n > 5778:
            raise Weigering("profiel")
        self.d = [0] + list(accumulate(k - 1 for k in self.p[:-1]))
        if sum(a+1 for a in self.d[1:]) > 100000:
            raise Weigering("modelgrens voor rijschrijfacties")
        self.w = breedte
        self.piek = self.schrijfsels = 0
        ruimte = 3*(n+1) - self.d[-1]-1
        # Hogere rijen worden later gebruikt en vragen meer actieve stappen.
        def breed(j):
            return 1 + (2*j*(ruimte-m+1))//(m*(m-1)) if band is None else band
        self.rand = [None] + [[None]*min(breed(j), self.d[j]+1) for j in range(1, m)]
        werk = [None]*(self.d[-1]+1)
        assert all(self.rand[1:]) and len(werk)+sum(map(len,self.rand[1:])) <= 3*(n+1)
        self.plaatsen = len(werk)+sum(map(len, self.rand[1:]))
        # j is het aantal geopende maanden. Afstand d_j-a is invariant bij NEW.
        for j in range(m-1, 0, -1):
            k = self.p[j]
            som, factor = 0, 1
            for a in range(self.d[j]+1):
                if self.schrijfsels >= 100000:
                    raise Weigering("modelgrens voor rijschrijfacties")
                if a:
                    factor = schaal(factor, a+k-2, a)
                h = self.d[j]-a
                if j == m-1:
                    kind = 1
                elif h < len(self.rand[j+1]):
                    kind = self.rand[j+1][h]
                else:
                    kind = werk[h]
                som = self.controle(som + factor*kind)
                if h < len(self.rand[j]):
                    self.rand[j][h] = som
                else:
                    werk[h] = som
                self.schrijfsels += 1
        self.totaal = self.rand[1][0]
        assert self.schrijfsels == sum(a+1 for a in self.d[1:])

    def controle(self, v):
        self.piek = max(self.piek, v.bit_length())
        if v <= 0 or self.piek > self.w:
            raise Weigering("woordbreedte of teken")
        return v

    def factor(self, j, a):
        if j == len(self.p):
            return 1
        h = self.d[j]-a
        if not 0 <= h < len(self.rand[j]):
            raise Weigering("buiten bewaarde rijrand",j,h,len(self.rand[j]))
        return self.rand[j][h]

    def kies(self, rang, doel, toets=None):
        if type(rang) is not int or not 1 <= rang <= self.totaal:
            raise Weigering("rang")
        if type(doel) is not int or not 1 <= doel <= sum(self.p):
            raise Weigering("positie")
        c = [self.p[0]-1]
        woord = [1]
        z, basis, totaal, diepste = 0, 1, self.totaal, 0
        while len(woord) < doel:
            j = len(c)
            s = list(accumulate(c[z:]))
            a = s[-1] if s else 0
            assert 1 <= rang <= totaal == basis*self.factor(j, a)
            if toets:
                toets(woord, totaal, rang)
            if a and j < len(self.p):
                diepste = max(diepste, self.d[j]-a+1)
            f = self.factor(j, a-1) if a else 1
            actief = self.controle(basis*f) if a else 0
            assert actief <= totaal
            if rang > actief:
                assert j < len(self.p)
                rang -= actief
                totaal -= actief
                k = self.p[j]
                basis = self.controle(basis*math.comb(a+k-2, k-2))
                c.append(k-1)
                woord.append(j+1)
            else:
                # Cumulatieve aantallen van rechts naar links, zonder suffix-DP per kind.
                boven = actief
                for i in range(j-1, z-1, -1):
                    onder = schaal(boven, s[i-z-1], s[i-z]-1) if i > z else 0
                    if rang > onder:
                        assert c[i] > 1 or i == z
                        totaal = boven-onder
                        rang -= onder
                        basis = exact(totaal, f)
                        c[i] -= 1
                        z += int(c[i] == 0)
                        woord.append(i+1)
                        break
                    boven = onder
                else:
                    raise AssertionError("geen actief blok")
        assert 1 <= rang <= totaal == basis*self.factor(len(c), sum(c))
        if toets:
            toets(woord, totaal, rang)
        return woord, totaal, rang, diepste

def opsomming(p):
    # Alle multisetpermutaties, pas achteraf gefilterd op eerste en laatste posities.
    c = list(p)
    def zoek(w):
        if len(w) == sum(p):
            if (all(w.index(i)<w.index(i+1) for i in range(1, len(p))) and
                all(w[::-1].index(i)>w[::-1].index(i+1) for i in range(1, len(p)))):
                yield w
        else:
            for i in range(len(p)):
                if c[i]:
                    c[i] -= 1
                    yield from zoek(w+(i+1,))
                    c[i] += 1
    return list(zoek(()))

def klein():
    stats = Counter()
    for m in (2, 3, 4):
        for p in product(range(2, 6), repeat=m):
            if sum(p) > 10:
                continue
            legaal = opsomming(p)
            rij = Rijen(p, 128)
            assert len(legaal) == rij.totaal
            stats["profielen"] += 1
            aantallen, eerste = Counter(), {}
            for r, w in enumerate(legaal, 1):
                for i in range(1, len(w)+1):
                    aantallen[w[:i]] += 1
                    eerste.setdefault(w[:i], r)
            stats["unieke_prefixen"] += len(aantallen)
            for r, w in enumerate(legaal, 1):
                def toets(v, t, q):
                    v = tuple(v)
                    assert v == w[:len(v)] and t == aantallen[v] and q == r-eerste[v]+1
                    stats["rang_prefix_blok"] += 1
                v, t, q, _ = rij.kies(r, len(w), toets)
                assert (tuple(v), t, q) == (w, 1, 1)
                stats["woorden"] += 1
    for fout, proef in [
            ("profiel", lambda: Rijen((1, 2), 10)),
            ("profiel", lambda: Rijen((4, None), 10)),
            ("profiel", lambda: Rijen((False, 4), 10)),
            ("profiel", lambda: Rijen((123,)*47, 10)),
            ("modelgrens voor rijschrijfacties", lambda: Rijen((123,)*46, 40000)),
            ("rang", lambda: rij.kies(True, 1)), ("rang", lambda: rij.kies(0, 1)),
            ("rang", lambda: rij.kies(rij.totaal+1, 1)), ("positie", lambda: rij.kies(1, 0)),
            ("positie", lambda: rij.kies(1, sum(rij.p)+1)),
            ("buiten bewaarde rijrand", lambda: Rijen((4, 4), 16, 1).kies(1, 2)),
            ("woordbreedte of teken", lambda: Rijen((4, 4), 1))]:
        try:
            proef()
        except Weigering as e:
            assert e.args[0] == fout
            stats["weigeringen"] += 1
        else:
            raise AssertionError(fout)
    return dict(stats)

def analyse(p, woord, oud):
    # Zuivere reconstructie achteraf. Dit voert geen geboekt groepswerk uit.
    n, m = sum(p), len(p)
    c = list(p)
    j = z = 0
    groepen = []
    openingen = []
    for pos, symbool in enumerate(woord, 1):
        i = symbool-1
        assert z <= i <= j and i < m and (c[i] > 1 or (c[i] == 1 and i == z))
        u, r = m-j, n-pos+1
        if pos > 1 and z < j:
            groepen.append((pos, "ACTIVE", 1+u*r, 1+u*r))
        if i == j:
            openingen.append(pos)
            if pos > 1:
                groepen.append((pos, "NEW", 1+(u-1)*r, 1))
            j += 1
        c[i] -= 1
        z += int(c[i] == 0)
    assert sum(g[2] for g in groepen) == oud
    nieuw = sum(g[3] for g in groepen)
    bespaard = sum((m-h)*(n-pos+1) for h, pos in enumerate(openingen[1:], 2))
    maximum = (m-1)*(m-2)*(3*n-m)//6
    assert oud-nieuw == bespaard <= maximum == sum((m-h)*(n-h+1) for h in range(2,m+1))
    def grens(cap, kolom):
        gebruikt = 0
        for pos, groep, *kosten in groepen:
            last = kosten[kolom]
            if gebruikt+last > cap:
                return dict(positie=pos, groep=groep, voor=gebruikt, last=last, vereist=gebruikt+last)
            gebruikt += last
        return dict(geboekt=gebruikt)
    assert grens(100000, 1)["vereist"] == 1+(m-1)*(n-1)
    assert grens(5000000, 0)["positie"] == {520:82, 2122:19, 3332:28}[len(woord)]
    return dict(oud=oud, v3_rekenkundig=nieuw, maximale_besparing=maximum,
                ondergrens_v3=oud-maximum, verschil_met_5M=nieuw-5000000,
                ACTIVE=sum(g[1]=="ACTIVE" for g in groepen), NEW=len(openingen)-1,
                openingen=openingen, oud_5M=grens(5000000,0), v3_5M=grens(5000000,1),
                v3_100k=grens(100000,1))

def randproeven(rij, pos, r, v, t, q):
    # Het geselecteerde prefix is een aaneengesloten lexicografisch ranginterval.
    laag, hoog = r-q+1, r+(t-q)
    assert 1 < laag < r < hoog < rij.totaal
    for rang, rest in ((laag,1), (r-1,q-1), (r+1,q+1), (hoog,t)):
        w, blok, lokaal, _ = rij.kies(rang,pos)
        assert (w, blok, lokaal) == (v, t, rest)
    links, lt, lq, _ = rij.kies(laag-1,pos)
    rechts, rt, rq, _ = rij.kies(hoog+1,pos)
    assert links < v < rechts and lt == lq and rq == 1 and rt >= 1
    # De grootste rang kiest steeds het hoogste geldige symbool.
    c, j, z, laatste = list(rij.p), 0, 0, []
    for _ in range(pos):
        i = max(i for i in range(z, min(j+1,len(c))) if c[i] > 1 or (i == z and c[i] == 1))
        laatste.append(i+1)
        j = max(j,i+1)
        c[i] -= 1
        z += int(c[i] == 0)
    w, blok, lokaal, _ = rij.kies(rij.totaal, pos)
    assert w == laatste and lokaal == blok
    # Rang één begint met de volledige eerste maand. Diepe randen worden geweigerd.
    breed = len(rij.rand[1])
    assert breed < rij.p[0]-1
    w, _, lokaal, _ = rij.kies(1, breed)
    assert w == [1]*breed and lokaal == 1
    try:
        rij.kies(1, breed+1)
    except Weigering as e:
        assert e.args == ("buiten bewaarde rijrand",1,breed,breed)
    else:
        raise AssertionError("begrenzing eerste rij")
    return dict(binnen=4, aangrenzend=2, laatste_rang=True, rang_een_bewezen_tot=breed,
                rang_een_geweigerd_op=breed+1, interval_begin_sha256=hashgetal(laag),
                interval_eind_sha256=hashgetal(hoog))


def canoniek(mapnaam, pos):
    nummer, zipsha, invoersha, orakelsha, digest, oud, maand, dag, w = PIN[pos]
    pad = mapnaam / f"{nummer}.zip"
    assert pad.stat().st_size < 65536 and sha(pad.read_bytes()) == zipsha
    with zipfile.ZipFile(pad) as z:
        aantal = len(z.namelist())
        assert z.testzip() is None
        invoer, = [z.read(n) for n in z.namelist() if n.endswith("input.json")]
        orakel, = [z.read(n) for n in z.namelist() if n.endswith("oracle.edn")]
        assert sha(invoer) == invoersha and sha(orakel) == orakelsha and digest.encode() in orakel
    d = json.loads(invoer)
    p = d["profile"]
    assert d["project_id"] == PROJECT and d["search_budget"] == 128
    assert int(d["target_day"])-int(d.get("open_gate_day",d.get("year_open_gate_day"))) == pos
    assert len(p) == d["month_count"] and min(p) >= 4 and 252 <= sum(p) <= 5778
    r = int(d["weaving_rank"])
    assert hashgetal(r).encode() in orakel
    rij = Rijen(p, w)
    assert rij.totaal == int(d["weaving_total"])
    v, t, q, diepte = rij.kies(r, pos)
    assert len(v) == pos and sha(",".join(map(str,v)).encode("ascii")) == digest
    assert (v[-1], v.count(v[-1])) == (maand, dag)
    boeking = analyse(p, v, oud)
    assert boeking["NEW"] == len(p)-1 and boeking["ACTIVE"] == pos-1
    # Ieder volgend openingssymbool is hier voorafgegaan door een actieve groep.
    marge = min(len(rij.rand[j])-1-(plek-j)
                for j, plek in enumerate(boeking["openingen"][1:], 1))
    assert marge >= 0
    proeven = randproeven(rij, pos, r, v, t, q)
    return dict(rangproeven=proeven, artefact=nummer, zip_sha256=zipsha, bestanden=aantal, positie=pos,
                dagen=sum(p), maanden=len(p), maand=maand, dag=dag, prefix_sha256=digest,
                totaal_sha256=hashgetal(rij.totaal), rang_sha256=hashgetal(r),
                blok_sha256=hashgetal(t), restrang_sha256=hashgetal(q),
                dp_rijschrijfacties=rij.schrijfsels, dp_opslagplaatsen=rij.plaatsen,
                laatste_band=len(rij.rand[-1]), hoogste_randindex=diepte, grootste_telling_bits=rij.piek,
                kleinste_randmarge=marge, boekingsanalyse=boeking)

if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (75, 80))
    resource.setrlimit(resource.RLIMIT_AS, (256<<20, 256<<20))
    begin = time.monotonic()
    uitvoer = dict(project=PROJECT, soort="los rijmodel", productie=False,
                   native=False, fase2_aanvaard=False, klein=klein(),
                   gevallen=[canoniek(Path(sys.argv[1]), pos) for pos in PIN])
    uitvoer.update(wandtijd_s=round(time.monotonic()-begin,6),
                   piek_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps(uitvoer, indent=2, sort_keys=True))
