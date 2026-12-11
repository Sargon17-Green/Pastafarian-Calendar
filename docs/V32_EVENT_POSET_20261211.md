# V32፡ ኪዳነ event-poset ወሰማዕተ treewidth

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

ድኅረዚ [ስሌተ ክፍላት ወወሰነ ዝክር](V32_BOUNDARY_POLYNOMIAL_20261211.md)።

## ምእትዋት ወውጽአት

ምንጭ `bc4c8000dd5c5443ff288292823ee9292883631a`።
S>=0፡ m<=47፡ 2<=L_j<=123፡ S+sum(L)<=5778።
L_j=2/3 ለQA ባሕቲቱ ከመ ቀዳሚ ኪዳን።
ውጽአት exact N፡ event DAG፡ bags/parents ዘtree decomposition፡
ወboundary መዝገብ ምስለ ልክዐ ዝክር።
አኮ Native ኮድ፡ አኮ rank/unrank ውላጤ።

## ሕብረት በአሐድ ለአሐድ

ነፍስ ወከፍ label j ይኹን chain e_(j,0)<...<e_(j,L_j-1)።
ወስክ first_j<first_(j+1) ወlast_j<last_(j+1)።
ለS>0፡ ነጻ chain a_0<...<a_(S-1) ወlast_a<last_0።
አልቦ first_a<first_0። ለm=0፡ chain ዘS ባሕቲቱ፡ N=1።

ለነፍስ ወከፍ word፡ r-ኛ ክሥተተ label j ይኹን e_(j,r)።
በዝንቱ አልቦ ምርጫ ወአልቦ factorial ዘመድገም።
ሕጋዊ word ይዕቀብ ኵሎ chains ወfirst/last edges፤
linear extension ይሁብ ሕጋዊ word በመምላሰ events ኀበ labels።
ክልኤቱ ግብራት ይትመላለሱ በትክክል።

## ሰማዕተ treewidth<=2

ቅድሚያ አውጽእ chain ዘS እምቀዳሚ እስከድኅራይ።
ድኅረዚ ነፍስ ወከፍ rung ዘlabel፡ ውስጣዊ events
r=1..L_j-2 አውጽእ በሥርዓት። ተረፉ first_j,last_j።
እምዝ first_0,last_0,first_1,last_1,... አውጽእ።
በነፍስ ወከፍ ግብር እስከ2 ጎረቤታት ባሕቲቶሙ ይተርፉ፤
fill edge ያስሮሙ። Bag={event}+later-neighbors፡ |bag|<=3።
Parent ውእቱ bag ዘቀዳሚ later-neighbor፤ አልቦ እመኮነ root ባዶ።
ኵሉ edge በbag ይነብር፤ መካናተ ነፍስ ወከፍ vertex ተያይዘው ይነብሩ።
ዝንቱ ስፋት ዘundirected cover graph ውእቱ፡ አኮ width ዘposet።
Fill edges አኮ ሐዲስ precedence፤ በcount ኢይትጠቀሙ።

## ኪዳነ separator ቍጽር

Message ይዕቀብ permutation pi ዘbag ወgap counts g_0..g_k።
W(pi,g) ቍጽረ ሥርዓታት ውስጣዊ events ውእቱ።
ኵሉ ውስጣዊ event በgap አሐዱ ይነብር።

Introduce v፡ አሐዱ gap g_i ይክፈል a ወg_i-a፡ 0<=a<=g_i።
W ኢይትባዛ፤ ሥርዓት ዘgap በቀዳማይ a ባሕቲቱ ይክፈል።
Forget v፡ ክልኤቱ ጎረቤት gaps ይድመሩ ምስለ1 ዘv።
Join ዘክልኤቱ ዘኢይትካፈሉ interiors፡

`W(pi,g+h) += W1(pi,g)*W2(pi,h)*product_i C(g_i+h_i,g_i)`።

Original edges ዘበbag ይገድቡ permutation።
አሐዱ root ባዶ ይቀበል gap N_events ወቍጽረ N።
ኮድ ይፈትን generic separator እስከ24 events፤
አኮ ግብረ ዝንቱ generic table ለ5778።

## ዘboundary ቀሊል መዝገብ

F_j(k) ይቁጸር words ዘlabels<=j፡ k events ቅድመ first_j።
last_j ድኅራይ ውእቱ። n=S+sum_(i<j)L_i፡ r=L_j።
ለj=0፡ P_0(k)=1 ለ0<=k<=S።
ለj>0፡ P_j(k)=sum_(h<k)F_(j-1)(h)።

`F_j(k)=P_j(k)*C(n-k+r-2,r-2)`, 0<=k<=n።

እምn ቀዳማይ events፡ k ይቀድሙ first_j።
ዘተረፉ n-k ይትቀላቀሉ ምስለ r-2 ውስጣዊ events፤
last_j ይነብር በፍጻሜ። እምዝ binomial ይመጽእ።
እንዘ k ይንእስ፡ prefix በመንሣእ F_(j-1)(k) ይትሐደስ፤
binomial እምC(t+r-2,r-2) ኀበC(t+r-1,r-2)
በ(t+r-1)/(t+1) ይትሐደስ። ክፍል ጽድቅ ውእቱ።
ዝንቱ ሕብረት ምስለ ቀዳሚ row oracle ተጸንዐ፤
አኮ ሰማዕተ ዘበጊዜ ፈጣን ሐዲስ ፍኖት።

## ፍሬ ወአናቅጽ

[ኮድ](../tests/sm83_v32_event_poset_qa.js)፤
[ፍሬ](../tests/evidence/sm83_v32_event_poset_20261211.json)፤
[log](../tests/evidence/sm83_v32_event_poset_host_20261211.log)።
105 ንኡሳን ምእትዋት፡423671 multiset words፡8732 ሕጋዊ words።
ኵሉ word በfirst/last ወበDAG edges ተነጻጸረ።
Generic separator፡ boundary recurrence፡ exhaustive oracle፡
ወpinned row oracle ተሣነዩ። 4 ካልኣን ምእትዋት እስከ18 events።
13 ዐበይት/ወሰን ምእትዋት፡ boundary N ምስለ oracle ተሣነየ።
6 actual counts ተዐቀቡ። 7 ዘእምአፍአ ወሰን ምእትዋት ተከልኡ።
20.172 s በHost፡ heap640 MiB፡ wall240 s/outer250 s።
ፍትነት በbase bc4c800 ወworking tree ዘተወለጠ፡3 source SHA256።

[ሰማዕተ bags](../tests/evidence/sm83_v32_event_poset_certificates_20261211.json.gz)፡
13 certificates፡48407 vertices፡48806 edges፡treewidth<=2።
Plain2150705 B፡SHA256 `97213dcd21cb45ecee67c25d76e1ef26bc65de6d5935f98d2823d7fb2eefc36e`።
Gzip706823 B፡SHA256 `267953bf51753eac2a6a7687df86778d368ec693a9f042534f663094bde9fe16`።
[Python ዘርእሱ](../tests/sm83_v32_event_poset_certificate_audit.py)
ምእትዋት፡vertices፡edges፡DAG፡edge coverage ወbag connectedness መርመረ።
[ፍሬ](../tests/evidence/sm83_v32_event_poset_certificate_audit_20261211.json) ሰመረ።

L5778፡ Nbits31483፡133010 cells። አሐዱ row ዘቍጽር
payload21976253 B፤ ክልኤቱ42905166 B። አኮ Host heap።
አልቦ keys/indices/allocator/scratch/prefix/rank በዝንቱ ልክዕ።
`21976253 B>98134 B`፤ ውሱን materialized table ኢሐለወ ወሰነ ዝክር።
24584808800 coefficient-product byte pairs። እመ schoolbook
በነፍስ ወከፍ pair በውሑድ4 T፡98339235200 T>8426880000 T።
አኮ ወሰነ ኵሉ ውክልና ወኵሉ ብዜት ፈጣን።
ሰማዕተ treewidth ወቍጽር PASS፤ Native ኢተገብረ፤ Stage1 ኢተቀበለ።

## CI ወታሪክ

CI48855173653 ተፈጸመ28/28፡28 logs በexact SHA bc4c800፡20 ZIP SHA256/CRC።
Karatsuba job150230893609፡artifact16561431246፡520954 B፡
SHA256 `f375d0087c55110a67c94235b83aca4ac75a650d4a8839546664631a7a30440b`።
Manifest12/12፡SOURCE_SHA፡6 sources፡RESULT ዘእንበለ elapsed/SHA፡
plain histogram ወPython audit ተሣነዩ።
[ሰማዕት](../tests/evidence/sm83_v32_karatsuba_ci_20261211.json)።
[ቀዳሚ መዝገብ](HANDOFF_EVENT_POSET_20261211.md) ተዐቀበ።
/Pending_User_Execution ኵሉ ገጽ ተመርመረ፡22 ሰነዳት ዘካልእ ተግባር፡
አልቦ ጥማረ SM83፡ አልቦ ዘተጠፍአ።

## NEXT፡ ኪዳነ ውሱን ውክልና ዘboundary polynomial

መርምር ሐዲስ CI በrun/job/log/SHA/artifact፤ ኢትድገም dispatch።
እምሐዲስ boundary ሕብረት፡ A_j(z)=sum_k F_j(k)z^k፡Theta=z*d/dz።
ለj=0፡ P(z)=(1-z^(S+1))/(1-z)።
ለj>0፡ P(z)=(z*A_(j-1)(z)-A_(j-1)(1)*z^(n+1))/(1-z)።
ድኅረዚ `A_j(z)=product_(q=1..r-2)(n+q-Theta) P(z)/(r-2)!`።
ዝንቱ ኪዳነ ቀጻሊ ምርመራ ውእቱ፡ አኮ ኮድ ዘእዜ ዘተፈተነ።
ምእትዋት ወውጽአት ዘላዕሉ ይትዐቀቡ፤
ዘz^(n+1) ውላጤ ኢይትረፍ፤ አጽንዕ exact cancellation በz=1።
ቅድሚያ ንኡስ sparse/factored ውክልና፡ degree ወcoefficient support፡
ክፍል ጽድቅ፡ ዝክር/T መዝገብ፤ oracle ዘboundary/exhaustive ዘእዜ።
አልቦ degree truncation ወአልቦ ዘኢተመጠነ speedup።
ወሰናት98134 B/8426880000 T/120000 frames ኢይትወለጡ።
Stage1 ዘተርኅወ፡ G=ድልው፤ አልቦ ስእለተ እግዚአ ተግባር።
አልቦ Stage2/main/merge/release።
