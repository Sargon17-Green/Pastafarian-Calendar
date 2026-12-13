#!/usr/bin/env python3
"""Afzonderlijk rekenmodel voor de prefix. Geen datumroute of nieuwe boeking.
Linux, Python 3.11+, originele archieven als <artefactnummer>.zip.
Voorbeeld: timeout -k 5 85 python3 -S restledger_kolommen.py . 2122
"""
import json
import math
import resource
import sys
import time
import zipfile
from collections import Counter
from itertools import accumulate, product
from pathlib import Path

import restledger_deelrij as oud

PROJECT = "PC-BRANCH-CLOJURE-DUTCH"
CAP = 100000                 # Uitsluitend de aanvullende grens voor rijcellen
PLAFOND = {                 # scalaire bewerkingen, bitwerk, nuttige gegevens
    520: (550000000000, 65000000000000000000000, 1000000000),
    2122: (4877235271424, 39403835375643813315968, 344031454),
    3332: (5600000000000, 820000000000000000000000, 1550000000),
}


class Stop(Exception):
    pass


def certificaat(p, doel):
    m, n = len(p), sum(p)
    b = 6765 if doel == 2122 else 2*n*m.bit_length()+2*n.bit_length()+8
    w = 22470 if doel == 2122 else 2*b+2
    q = 1+(doel-1)*m
    scalar = 256*(q*((m+1)*(n+1)+n+m+1)+doel*(m+1)**2+n+doel+1)
    tekens = 4*b+8*m+8*doel+256
    bit = (16*scalar+32*tekens)*(w+1)**2
    volume = w*(3*(n+1)+4*m+doel+128)+8*tekens+16*(w+1)
    if doel == 2122:
        volume += 2*2049*(m+3)*13
    if any(x > y for x, y in zip((scalar, bit, volume), PLAFOND[doel])):
        raise Stop("certificaat")
    return dict(scalar=scalar, bitwerk=bit, volume=volume, woord=w)


class Meter:
    """Alle niet-negatieve numerieke kernoperaties. Besturing apart begrensd."""
    def __init__(self, w, s, bit):
        self.w, self.s, self.bit = w, s, bit
        self.aantal = Counter()
        self.werk = self.piek = self.primitieven = 0
        self.piek_tussenbits = self.piek_tussenwoorden = 0

    def reken(self, op, a, b, c, extra=None):
        x, y = max(1, a.bit_length()), max(1, b.bit_length())
        z = max(1, c.bit_length())
        extra_bits = max(1, extra.bit_length()) if extra is not None else 0
        breed = max(x, y, z, extra_bits)
        self.piek_tussenbits = max(self.piek_tussenbits, x+y+z+extra_bits)
        self.piek_tussenwoorden = max(self.piek_tussenwoorden, 3+int(extra is not None))
        if min(a, b, c) < 0 or breed > self.w:
            raise Stop("woord", op, breed)
        self.piek = max(self.piek, breed)
        self.werk += x*y if op in ("mul", "div", "mod") else max(x, y)+1
        self.aantal[op] += 1
        self.primitieven += 1
        if self.primitieven > self.s or self.werk > self.bit:
            raise Stop("rekenwerk")
        return c

    def plus(self, x, y):
        return self.reken("add", x, y, x+y)

    def min(self, x, y):
        return self.reken("sub", x, y, x-y)

    def maal(self, x, y):
        return self.reken("mul", x, y, x*y)

    def groter(self, x, y):
        return self.reken("compare", x, y, x > y)

    def deel(self, x, y):
        if y <= 0:
            raise Stop("deler")
        q, r = divmod(x, y)
        if self.reken("mod", x, y, r, q) or q <= 0:
            raise Stop("geen positieve exacte deling")
        return self.reken("div", x, y, q)

    def schaal(self, a, t, n):
        x, y = t, n
        while y:
            x, y = y, self.reken("mod", x, y, x % y)
        return self.maal(self.deel(a, self.deel(n, x)), self.deel(t, x))

    def kies(self, a, k):
        # C(a+k,k), geen ongemeten aanroep van math.comb in de kern.
        v = 1
        for i in range(1, k+1):
            v = self.deel(self.maal(v, self.plus(a, i)), i)
        return v

    def stand(self):
        return dict(operaties=dict(self.aantal), rekenstappen=self.primitieven,
                    bitwerk=self.werk, grootste_woord=self.piek,
                    piek_primitief_woorden=self.piek_tussenwoorden,
                    piek_primitief_bits=self.piek_tussenbits)


def indeling(d, n, doel, b):
    m = len(d)
    aantallen = [0, d[1]+1]+[max(0, min(d[j], doel-j)//b+1) for j in range(2, m)]
    grens = 3*(n+1)
    start = [0]*m
    vrij = grens
    piek = 0
    for j in range(m-1, 0, -1):
        vrij -= aantallen[j]
        start[j] = vrij
        piek = max(piek, grens-vrij+d[j]+1)
    # Tijdens selectie is het werkgebied vrij voor ten hoogste m*b factoren.
    if piek > grens or vrij < m*b:
        return None
    return start, dict(stap=b, ankers=grens-vrij, bouwplaatsen=piek,
                                  selectieplaatsen=grens-vrij+m*b, plaatsgrens=grens)


class Kolommen:
    def __init__(self, p, doel, cert, cap=CAP, stap=None):
        self.m, self.n = len(p), sum(p)
        if not (2 <= self.m <= 47 and self.n <= 5778 and
                all(type(x) is int and 2 <= x <= 123 for x in p)):
            raise Stop("profiel")
        if type(doel) is not int or not 1 <= doel <= self.n:
            raise Stop("positie")
        if type(cap) is not int or not 1 <= cap <= CAP:
            raise Stop("modelgrens")
        self.p, self.doel, self.cap = tuple(p), doel, cap
        self.d = [0]+list(accumulate(x-1 for x in p[:-1]))
        self.bouw = sum(x+1 for x in self.d[1:])
        if self.bouw > cap:
            raise Stop("opbouw vooraf", self.bouw)
        for b in range(1, 8) if stap is None else [stap]:
            if type(b) is not int or not 1 <= b <= 7:
                raise Stop("stap")
            ontwerp = indeling(self.d, self.n, doel, b)
            if ontwerp:
                break
        else:
            raise Stop("plaatsen vooraf")
        self.b = b
        self.start, self.plan = ontwerp
        self.plan.update(bouw=self.bouw, bovengrens=self.bouw+doel-1)
        # Ruime bovengrens voor de besturingsstappen, los van exact getelde
        # kernoperaties. Ook de maximaal 2^(b-1) afzonderlijke termen tellen.
        self.bediening = 256*(self.bouw+self.n+self.m+1+doel*(
            self.m*(b+32)+2**(b-1)*(b+1)+b*b*123+32))
        self.plan["besturingsgrens"] = self.bediening
        # Per masker hoogstens b-1 factoren, een product met een anker
        # en één optelling. Per overgang hoogstens b² nieuwe factoren.
        arit = 6*self.bouw+doel*(2**(b-1)*(b+1)+b*b*121*4+48*self.m+512)
        self.plan.update(rekengrens=arit, scalargrens=arit+self.bediening,
                         bitgrens=arit*cert["woord"]**2+64*self.bediening)
        if self.plan["scalargrens"] > cert["scalar"] or self.plan["bitgrens"] > cert["bitwerk"]:
            raise Stop("werk vooraf")
        self.cert = cert
        s = cert["scalar"]-self.bediening
        bit = cert["bitwerk"]-64*self.bediening
        if min(s, bit) < 1:
            raise Stop("besturing vooraf")
        self.ledger = Meter(cert["woord"], min(s, arit), bit)
        self.pool = [None]*(3*(self.n+1))
        self.schrijf = self.termen = self.factoren = self.binnen = 0
        self.vak = -1
        self.vakpiek = self.vakbezet = 0
        self.bouw_rijen()

    def adres(self, j, h):
        if j == 1:
            return self.start[1]+h
        q, r = divmod(h, self.b)
        return self.start[j]+q if not r and j+h <= self.doel else h

    def bouw_rijen(self):
        L = self.ledger
        for j in range(self.m-1, 0, -1):
            som, factor = 0, 1
            for a in range(self.d[j]+1):
                h = self.d[j]-a
                if a:
                    factor = L.deel(L.maal(factor, L.plus(a, self.p[j]-2)), a)
                kind = 1 if j+1 == self.m else self.pool[self.adres(j+1, h)]
                som = L.plus(som, L.maal(factor, kind))
                self.pool[self.adres(j, h)] = som
                self.schrijf += 1
        assert self.schrijf == self.bouw
        self.totaal = self.pool[self.start[1]]
        for i in range(self.start[1]):
            self.pool[i] = None
        self.bouwmeter = L.stand()

    def factor(self, j, x):
        # Eén plaatshouder per (rij, offset) in het huidige interval.
        s = x-x % self.b
        if s != self.vak:
            assert s > self.vak
            for i in range(self.m*self.b):
                self.pool[i] = None
            self.vak = s
            self.vakbezet = 0
        i = j*self.b+(x-s)
        if self.pool[i] is None:
            self.pool[i] = self.ledger.kies(self.d[j]-x, self.p[j]-2)
            self.factoren += 1
            self.vakbezet += 1
            self.vakpiek = max(self.vakpiek, self.vakbezet)
            assert self.vakpiek <= self.m*self.b
        return self.pool[i]

    def anker(self, j, s):
        if j == self.m:
            return 1
        assert j == 1 or (s % self.b == 0 and j+s <= self.doel)
        return self.pool[self.adres(j, s)]

    def waarde(self, j, h, positie):
        if j == self.m:
            return 1
        assert 0 <= h <= self.d[j] and j+h <= self.doel
        t = h % self.b
        if j == 1 or not t:
            return self.anker(j, h)
        if self.schrijf >= self.cap:
            raise Stop("cel vooraf", self.schrijf, j, h, positie)
        self.schrijf += 1
        L, s = self.ledger, h-t
        even, oneven = 0, 0
        for masker in range(1 << t):
            lengte = masker.bit_count()
            if lengte > self.m-j:
                continue
            rij, productwaarde = j, 1
            for i in range(t-1, -1, -1):
                if masker & (1 << i):
                    productwaarde = L.maal(productwaarde, self.factor(rij, s+i))
                    rij += 1
            term = L.maal(productwaarde, self.anker(rij, s))
            if lengte % 2:
                oneven = L.plus(oneven, term)
            else:
                even = L.plus(even, term)
            self.termen += 1
        if not L.groter(even, oneven):
            raise Stop("ongeldig verschil")
        return L.min(even, oneven)

    def selecteer(self, rang, toets=None):
        if self.binnen:
            raise Stop("eenmalige instantie")
        self.binnen = 1
        L = self.ledger
        if type(rang) is not int or rang < 1 or L.groter(rang, self.totaal):
            raise Stop("rang")
        c, z, h = [self.p[0]-1], 0, 0
        blok, basis, woord = self.totaal, 1, [1]
        while True:
            if rang < 1 or L.groter(rang, blok):
                raise Stop("invariant")
            if toets:
                toets(woord, blok, rang)
            if len(woord) == self.doel:
                return woord, blok, rang
            j, a = len(c), self.d[len(c)]-h if len(c) < self.m else self.n-self.m-h
            f = self.waarde(j, h+1, len(woord)+1) if a else 1
            actief = L.maal(basis, f) if a else 0
            if L.groter(actief, blok):
                raise Stop("actief")
            if L.groter(rang, actief):
                assert j < self.m
                rang, blok = L.min(rang, actief), L.min(blok, actief)
                basis = L.maal(basis, L.kies(a, self.p[j]-2))
                c.append(self.p[j]-1)
                woord.append(j+1)
            else:
                som, boven = a, actief
                for i in range(j-1, z-1, -1):
                    links = L.min(som, c[i])
                    onder = L.schaal(boven, links, L.min(som, 1)) if i > z else 0
                    if L.groter(rang, onder):
                        assert c[i] > 1 or i == z
                        blok, rang = L.min(boven, onder), L.min(rang, onder)
                        basis = L.deel(blok, f)
                        c[i] -= 1
                        z += int(c[i] == 0)
                        woord.append(i+1)
                        h += 1
                        break
                    som, boven = links, onder
                else:
                    raise Stop("geen actief symbool")

    def meting(self):
        l = self.ledger
        return dict(cellen=self.schrijf, herstel=self.schrijf-self.bouw,
                    termen=self.termen, losse_factoren=self.factoren, piek_factoren=self.vakpiek,
                    **l.stand(),
                    scalar_met_besturingsgrens=l.primitieven+self.bediening,
                    bitwerk_met_besturingsgrens=l.werk+64*self.bediening)


def invoer(mapnaam, doel):
    nr, zh, ih, oh, dh, bits, maand, dag = oud.PIN[doel]
    pad = mapnaam/f"{nr}.zip"
    assert pad.stat().st_size < 65536 and oud.sha(pad.read_bytes()) == zh
    with zipfile.ZipFile(pad) as z:
        assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist())
        raw, = [z.read(n) for n in z.namelist() if n.endswith("input.json")]
        ref, = [z.read(n) for n in z.namelist() if n.endswith("oracle.edn")]
        assert oud.sha(raw) == ih and oud.sha(ref) == oh and dh.encode() in ref
        aantal = len(z.namelist())
    x = json.loads(raw)
    p, r, t = tuple(x["profile"]), int(x["weaving_rank"]), int(x["weaving_total"])
    assert x["project_id"] == PROJECT and x["search_budget"] == 128 and len(p) == x["month_count"]
    assert int(x["target_day"])-int(x.get("open_gate_day", x.get("year_open_gate_day"))) == doel
    assert oud.hashgetal(r).encode() in ref and 1 < r < t
    return p, r, t, dict(artefact=nr, zip_sha256=zh, crc=aantal, invoer_sha256=ih, orakel_sha256=oh)


def getuige(p, doel, kop, direct):
    # Constructie onafhankelijk van de selector: elk actief symbool is het
    # kleinst mogelijke. Alleen bij openen worden eerdere blokken gepasseerd.
    m = len(p)
    c, v, h, punten = [p[0]-1], [1], 0, {}

    def basis():
        return math.prod(math.comb(s-1, k-1) for s, k in zip(accumulate(c), c) if k)

    def vul(grens):
        nonlocal h
        assert h <= grens
        while h < grens:
            i = next(i for i, k in enumerate(c) if k)
            v.append(i+1)
            c[i] -= 1
            h += 1

    for j in range(1, m-1):
        vul(0 if direct or j == 1 else kop[j+1])
        assert sum(c) > 0
        punten[j] = (h+1, basis())
        c.append(p[j]-1)
        v.append(j+1)
    vul(doel-(m-1))
    assert len(v) == doel
    # Nog één ongeopende maand. De som van binomialen is een binomiaal.
    blok = basis()*math.comb(sum(c)+p[-1]-1, p[-1]-1)
    return v, blok, punten


def rang_van_getuige(p, punten, totaal):
    # Afzonderlijke referentie met één volledige werkrij, geen kolomexpansie.
    d = [0]+list(accumulate(k-1 for k in p[:-1]))
    kosten = sum(k+1 for k in d[1:])
    assert kosten <= CAP
    werk = [1]*(d[-1]+1)
    rang = 1
    for j in range(len(p)-1, 0, -1):
        som = 0
        for a in range(d[j]+1):
            h = d[j]-a
            som += math.comb(a+p[j]-2, p[j]-2)*werk[h]
            werk[h] = som
        if j in punten:
            h, b = punten[j]
            rang += b*werk[h]
    assert werk[0] == totaal
    return rang


def oud_pad(p, doel, bits, r, v, blok, maximaal):
    vorige = oud.Deelrij(p, bits)
    n = vorige.bouw+maximaal
    try:
        def toets(w, t, q):
            assert w[-1] == v[len(w)-1]
        x = vorige.kies(r, doel, toets)
    except oud.Weigering as e:
        assert n > CAP and e.args[:2] == ("herstelcap", CAP) and not vorige.cache
        return dict(weigering=list(e.args), resultaat=False, gemeten=vorige.bouw+vorige.herstel)
    assert n <= CAP and x == (v, blok, 1) and vorige.herstel == maximaal
    return dict(resultaat=True, gemeten=vorige.bouw+vorige.herstel)


def samenvatting(v, t, q):
    return dict(prefix_sha256=oud.digest(v), blok_sha256=oud.hashgetal(t),
                restrang_sha256=oud.hashgetal(q), maand=v[-1], dag=v.count(v[-1]))


def herordening(p, doel, cert):
    uit = {}
    for naam, aflopend in (("oplopend", False), ("aflopend", True)):
        perm = tuple(sorted(p, reverse=aflopend))
        bouw = sum((len(p)-1-i)*(k-1)+1 for i, k in enumerate(perm[:-1]))
        uit[naam] = dict(bouw=bouw, opbouw_past=bouw <= CAP)
        if bouw > CAP:
            try:
                Kolommen(perm, doel, cert)
            except Stop as e:
                assert e.args == ("opbouw vooraf", bouw)
                uit[naam]["weigering"] = list(e.args)
            else:
                raise AssertionError("opbouw")
    return uit


def boekingscontrole(p, v):
    # Onafhankelijke reconstructie achteraf. Geen toestemming om bij
    # onvoldoende groepsbudget het betreffende pad daadwerkelijk te starten.
    m, n, j, actief, nieuw, som, vorig = len(p), sum(p), 1, 0, 0, 0, 0
    beschikbaar = p[0]-1
    stops = {}
    for i, symbool in enumerate(v[1:], 1):
        assert 1 <= symbool <= j+1 and j <= m
        if beschikbaar:
            bedrag = 1+(m-j)*(n-i)
            som += bedrag
            vorig += bedrag
            actief += 1
            for limiet in (100000, 5000000):
                if som > limiet:
                    stops.setdefault(str(limiet), [i+1, "ACTIVE", som])
        if symbool == j+1:
            if j == m:
                raise AssertionError("te veel maanden")
            som += 1
            vorig += 1+(m-j-1)*(n-i)
            for limiet in (100000, 5000000):
                if som > limiet:
                    stops.setdefault(str(limiet), [i+1, "NEW", som])
            nieuw += 1
            beschikbaar += p[j]-1
            j += 1
        else:
            assert beschikbaar
            beschikbaar -= 1
    assert (vorig, som) == {520:(5218257, 3455694), 2122:(13056276, 9062099),
                             3332:(8579804, 5709134)}[len(v)]
    return dict(oud=vorig, met_restblok=som, actief=actief, nieuw=nieuw, eerste_tekort=stops)


def proef(mapnaam, doel):
    p, r, totaal, bron = invoer(mapnaam, doel)
    n, m = sum(p), len(p)
    cert = certificaat(p, doel)
    bits = cert["woord"]
    assert bits == oud.PIN[doel][5] and totaal.bit_length() <= bits
    d = [0]+list(accumulate(k-1 for k in p[:-1]))
    vrij = 3*(n+1)-2*(d[-1]+1)
    kop = [0, d[1]+1]+[min(d[j-1]+1, vrij*j//sum(range(2, m))) for j in range(2, m)]
    assert all(kop[j] < kop[j+1] <= d[j-1] for j in range(2, m-1))
    assert kop[-1] <= doel-(m-1) <= d[-1]
    maximum = sum(max(0, min(d[j-1], doel-j)-kop[j]+1) for j in range(2, m))
    kern = Kolommen(p, doel, cert)
    assert kern.totaal == totaal
    b = kern.b
    assert math.comb(d[1]+p[1]-2, p[1]-2) >= 2**(b-1)
    scherp = kern.bouw + doel-2-(doel-m+1)//b
    assert scherp <= CAP and kern.plan["bovengrens"] <= CAP
    uit = dict(positie=doel, bron=bron, profiel=p, certificaat=cert, plan=kern.plan,
               grens_alle_rangen=scherp, oud_herstel_max=maximum, oud_vraag_max=kern.bouw+maximum,
               opbouw=kern.bouwmeter, totaal_sha256=oud.hashgetal(totaal),
               eerste_active=1+(n-1)*(m-1), gevallen={})
    v, t, q = kern.selecteer(r)
    assert oud.digest(v) == oud.PIN[doel][4] and (v[-1], v.count(v[-1])) == oud.PIN[doel][6:]
    assert (oud.hashgetal(t), oud.hashgetal(q)) == oud.BLOK[doel]
    uit["herordening"] = herordening(p, doel, cert)
    uit["boekingscontrole"] = boekingscontrole(p, v)
    uit["gevallen"]["canoniek"] = dict(rang_sha256=oud.hashgetal(r), **samenvatting(v, t, q), **kern.meting())
    del kern
    for direct in (False, True):
        naam = "direct_openen" if direct else "ongunstig_voor_deelrij"
        v, t, punten = getuige(p, doel, kop, direct)
        if direct:
            # Het allerlaatste interval na m-1 openingen bevat ook alle
            # voortzettingen die de laatste maand onmiddellijk openen.
            rest = sum(p[:-1])-(m-1)
            basis = math.prod(math.comb(s-1, k-2) for s, k in
                              zip(accumulate(k-1 for k in p[:-1]), p[:-1]))
            rang = totaal-basis*math.comb(rest+p[-1]-1, p[-1]-1)+1
        else:
            rang = rang_van_getuige(p, punten, totaal)
            uit["oude_selectie"] = oud_pad(p, doel, bits, rang, v, t, maximum)
        assert 1 < rang < rang+t-1 < totaal
        kern = Kolommen(p, doel, cert, scherp if direct else CAP)
        assert kern.totaal == totaal and kern.b == b
        assert kern.selecteer(rang) == (v, t, 1)
        uit["gevallen"][naam] = dict(rang_sha256=oud.hashgetal(rang), **samenvatting(v, t, 1), **kern.meting())
        if direct:
            assert kern.schrijf == scherp
        del kern
    # Houd meerdere maanden ongeopend. Zo komen ook de lange producten
    # en beide tekens veelvuldig voor, onafhankelijk van de canonieke rang.
    j = next(j for j in range(2, m) if d[j] >= doel-j)
    rest = sum(p[:j])-j
    basis = math.prod(math.comb(s-1, k-2) for s, k in
                      zip(accumulate(k-1 for k in p[:j]), p[:j]))
    # Directe eerste j openingen vormen het laatste interval. De gewone
    # rijsom van de referentie levert de grootte op beide uiteinden.
    werk = [1]*(d[-1]+1)
    for i in range(m-1, j-1, -1):
        som = 0
        for h in range(d[i], -1, -1):
            som += math.comb(d[i]-h+p[i]-2, p[i]-2)*werk[h]
            werk[h] = som
    ondergrens = totaal-basis*werk[0]+1
    assert 1 < ondergrens < totaal and rest == d[j]
    c = [k-1 for k in p[:j]]
    verwacht = list(range(1, j+1))
    for _ in range(doel-j):
        i = next(i for i, k in enumerate(c) if k)
        c[i] -= 1
        verwacht.append(i+1)
    eindbasis = math.prod(math.comb(s-1, k-1) for s, k in zip(accumulate(c), c) if k)
    verwacht_blok = eindbasis*werk[doel-j]
    del werk
    kern = Kolommen(p, doel, cert)
    assert kern.selecteer(ondergrens) == (verwacht, verwacht_blok, 1)
    assert kern.schrijf <= scherp
    uit["gevallen"]["lange_producten"] = dict(rang_sha256=oud.hashgetal(ondergrens), geopend=j,
        **samenvatting(verwacht, verwacht_blok, 1), **kern.meting())
    del kern
    laatste = Kolommen(p, doel, cert, scherp-1)
    try:
        laatste.selecteer(rang)
    except Stop as e:
        assert e.args[:2] == ("cel vooraf", scherp-1)
        uit["min_een"] = dict(weigering=list(e.args), resultaat=False, **laatste.meting())
    else:
        raise AssertionError("één onder de grens")
    return uit


def klein():
    cert = dict(woord=128, scalar=10**10, bitwerk=10**17)
    aantal, lagen = Counter(), Counter()
    for m in range(2, 5):
        for p in product(range(2, 6), repeat=m):
            if sum(p) > 10:
                continue
            woorden = oud.opsomming(p)
            totaal, eerste = Counter(), {}
            for r, w in enumerate(woorden, 1):
                for i in range(1, len(w)+1):
                    totaal[w[:i]] += 1
                    eerste.setdefault(w[:i], r)
            aantal["profielen"] += 1
            aantal["woorden"] += len(woorden)
            for r, w in enumerate(woorden, 1):
                def controle(v, t, q):
                    sleutel = tuple(v)
                    assert sleutel == w[:len(v)] and t == totaal[sleutel] and q == r-eerste[sleutel]+1
                    aantal["prefix_blok_rang"] += 1
                for b in (1, 2, 3, 5, 7):
                    if not indeling([0]+list(accumulate(k-1 for k in p[:-1])), sum(p), sum(p), b):
                        continue
                    k = Kolommen(p, sum(p), cert, stap=b)
                    assert k.totaal == len(woorden)
                    assert k.selecteer(r, controle) == (list(w), 1, 1)
                    assert k.schrijf <= k.plan["bovengrens"]
                    lagen[b] += 1
                    aantal["termen"] += k.termen
    assert set(lagen) == {1, 2, 3, 5, 7}
    # Ieder masker ook voor langere reeksen, met een rechtstreekse rijreferentie.
    for m in (3, 5, 9, 12):
        for p in ((8,)*m, tuple(2+(7*i+5) % 11 for i in range(m))):
            d = [0]+list(accumulate(k-1 for k in p[:-1]))
            rijen = {}
            for j in range(m-1, 0, -1):
                som = 0
                for h in range(d[j], -1, -1):
                    som += math.comb(d[j]-h+p[j]-2, p[j]-2)*rijen.get((j+1, h), 1)
                    rijen[j, h] = som
            for b in range(1, 8):
                if not indeling(d, sum(p), sum(p), b):
                    continue
                k = Kolommen(p, sum(p), dict(cert, woord=1024), stap=b)
                for j, h in sorted(rijen, key=lambda x:x[1]):
                    assert k.waarde(j, h, j+h) == rijen[j, h]
                    aantal["rechtstreekse_cellen"] += 1
    for fout, verwacht in [
            (lambda: Meter(3, 20, 100).maal(3, 3), "woord"),
            (lambda: Meter(12, 20, 100).deel(5, 2), "geen positieve exacte deling"),
            (lambda: Meter(12, 1, 100).deel(4, 2), "rekenwerk"),
            (lambda: Meter(12, 20, 3).maal(3, 3), "rekenwerk"),
            (lambda: Kolommen((2, 2), 1, cert, 1), "opbouw vooraf"),
            (lambda: Kolommen((123,)*46, 1, cert), "opbouw vooraf"),
            (lambda: Kolommen((2, 2), 1, cert).selecteer(0), "rang"),
            (lambda: Kolommen((2, 2), 1, cert).selecteer(3), "rang"),
            (lambda: Kolommen((2, 2), 1, cert, True), "modelgrens")]:
        try:
            fout()
        except Stop as e:
            assert e.args[0] == verwacht
            aantal["weigeringen"] += 1
        else:
            raise AssertionError(verwacht)
    return dict(aantal, per_stap=dict(lagen))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Validatie verplicht")
    sys.set_int_max_str_digits(25000)
    resource.setrlimit(resource.RLIMIT_CPU, (75, 80))
    resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
    begin = time.monotonic()
    naam = sys.argv[2]
    resultaat = klein() if naam == "klein" else proef(Path(sys.argv[1]), int(naam))
    print(json.dumps(dict(project=PROJECT, model=True, productie=False, native=False,
                          fase2_aanvaard=False, resultaat=resultaat,
                          wandtijd_s=round(time.monotonic()-begin, 6),
                          piek_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
                     sort_keys=True, indent=2))
