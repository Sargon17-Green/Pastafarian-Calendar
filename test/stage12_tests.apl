⍝ Die Referenzachse beginnt bei Position −6. Position 0 ist der nächste verborgene Tropfen.
∇ z←sichtbar Stage12Timeline verborgen
  z←(verborgen[7 6 5 4 3 2 1]),sichtbar
∇

⍝ Reihenfolge je Position: ein, drei und sieben Schritte zurück.
⍝ 0 = bestätigter Indexfehler, 1 = richtiger Wert, 2 = tatsächlich gelesener abweichender Wert.
∇ z←Stage12PriorProbe;grund;werte;verborgen;speicher;achse;schritte;i;j;paar;platz;erwartet;gelesen;direkt;zugriff;n
  AssertEqual (⊂1) (⊂⎕IO) (⊂'Der Indexursprung bleibt eins')
  grund←¯15055671x
  werte←grund WorkCounts grund
  verborgen←BuildHidden werte
  speicher←werte BuildVisible verborgen
  achse←speicher Stage12Timeline verborgen
  AssertEqual (⊂,46) (⊂⍴speicher) (⊂'Der alte Speicher enthält nur die 46 sichtbaren Tropfen')
  AssertEqual (⊂,53) (⊂⍴achse) (⊂'Die Referenzachse enthält sieben verborgene und 46 sichtbare Tropfen')
  schritte←1 3 7
  z←138⍴¯1
  n←0
  :For i :In ⍳46
      :For j :In schritte
          paar←i j
          platz←i-j
          erwartet←achse[7+platz]
          n←n+1
          :If platz≥1
              gelesen←speicher MonsterPrior paar
              AssertEqual (⊂erwartet) (⊂gelesen) (⊂'Der Rückgriff auf einen sichtbaren Tropfen stimmt')
              z[n]←1
          :Else
              AssertEqual (⊂verborgen[1-platz]) (⊂erwartet) (⊂'Die Referenzachse trifft den verlangten verborgenen Tropfen')
              direkt←⎕EC 'speicher[paar[1]-paar[2]]'
              zugriff←⎕EC 'speicher MonsterPrior paar'
              AssertEqual (⊂direkt[1]) (⊂zugriff[1]) (⊂'Der Ergebniscode entspricht der unmittelbaren Indizierung')
              AssertEqual (⊂direkt[2]) (⊂zugriff[2]) (⊂'Der Fehlertyp entspricht der unmittelbaren Indizierung')
              :If 0≡zugriff[1]
                  z[n]←0
              :Else
                  gelesen←speicher MonsterPrior paar
                  AssertEqual (⊂speicher[platz]) (⊂gelesen) (⊂'Der tatsächlich gelesene Wert entspricht dem direkten Zugriff')
                  :If erwartet≡gelesen
                      z[n]←1
                  :Else
                      z[n]←2
                  :EndIf
              :EndIf
          :EndIf
      :EndFor
  :EndFor
  AssertEqual (⊂138) (⊂n) (⊂'Alle 138 Zugriffe wurden klassifiziert')
∇

∇ RunStage12Tests;ergebnisse;schritte;i;j;n;positiv;verborgen
  RunStage11Tests
  ergebnisse←Stage12PriorProbe
  schritte←1 3 7
  n←0
  positiv←0
  verborgen←0
  :For i :In ⍳46
      :For j :In schritte
          n←n+1
          :If i>j
              AssertEqual (⊂1) (⊂ergebnisse[n]) (⊂'Der sichtbare Zugriff ist grün')
              positiv←positiv+1
          :Else
              AssertTrue (⊂((ergebnisse[n]=0)∨(ergebnisse[n]=2))) (⊂'Der verborgene Zugriff scheitert oder liefert nachweislich einen falschen Wert')
              verborgen←verborgen+1
          :EndIf
      :EndFor
  :EndFor
  AssertEqual (⊂127) (⊂positiv) (⊂'Alle 127 positiven Positionen wurden erreicht')
  AssertEqual (⊂11) (⊂verborgen) (⊂'Alle elf verborgenen Zugriffe wurden erreicht')
  ⎕←'DISCOVERY06: 127 SICHTBARE UND ELF VERBORGENE ZUGRIFFE'
  ⎕←ergebnisse
∇
