# Validasyon Barrett — preparasyon sèlman

Baz fikse: cc31044a71c63703af5e65dfeebcb8898e351f04. Kandida QA fikse: 20a18e0b327e88e81f2a392cde872dc7f599235f. Fichye `source_lock.json` fikse tout 394/395 blob nan src/test. Pa itilize HEAD k ap deplase. Pa gen rezo, CI oswa chanjman sous nan kourè a.

## Kanpay regresyon

37 tès endividyèl Stage02/03/26–29 ak bigint; 74 pwosesis maksimòm. Tès odit wouj yo rele temwen orijinal yo; pa rele temwen yo yon dezyèm fwa. Suite rekirsif yo pa lanse pou evite repete Stage01–29. Konpare sòti, stderr ak exit egzak. Konfli ansyen tès scope Stage27/28/29 ki entèdi postStir12 sou facade ki pi resan pa konte kòm PASS menm si toude bò bay menm echèk. Nenpòt lòt echèk oswa timeout bloke. Sa se regresyon konplè nan lis fikse a, pa tout Stage01–55.

## Kanpay benchmark separe

8 pè AB/BA pou chak travay, 48 pwosesis maksimòm. Chak pwosesis gen chofaj epi mezi CPU Lua; tan miray separe. 12 apèl postStir12 sou sis vektè 6 bowls, 512 rès modulo 720, 512 rès negatif modulo M. Oracle Python kalkile tout bowls ak rès endepandamman epi konpare chak liy. Pa gen FullDate, Soak oswa reklamasyon sou vitès tout kalandriye.

Kritè pwopoze (pa yon akseptasyon pwodiksyon): medyàn rapò CPU A/B >=1.10 pou stir, 7/8 pè pi rapid; medyàn A/B >=1/1.10 pou fallback; medyàn CPU chak bò chak klas >=0.1s, sinon TIMING_INCONCLUSIVE. Kenbe tout mezi, pa retire outliers, pa repete apre rezilta.

## Egzekisyon (NOT_RUN; mande nouvo otorizasyon)

Linux/WSL, Python3, binè egzak Lua5.3.6 SHA256 fikse nan kourè a. De kopi src/test ki gen egzak blob yo. Fè preflight resous lame ak pwovizyon tanporè anvan lansman; kourè a pa enstale anyen. Egzanp apre otorizasyon sèlman:

    python3 run_validation.py regression --base /path/A --qa /path/B --lua /path/lua5.3 --out /path/evidence-regression --authorize RUN_ONCE_AFTER_OWNER_APPROVAL
    python3 run_validation.py benchmark --base /path/A --qa /path/B --lua /path/lua5.3 --out /path/evidence-benchmark --authorize RUN_ONCE_AFTER_OWNER_APPROVAL

Chak pwosesis: CPU110s, wall120s, AS768MiB, FSIZE16MiB; kanpay 900s. Pa konfonn AS ak RSS. Yon sèl pwosesis Lua alafwa. Dosye rezilta nouvo obligatwa; pa overwrite; manifest, stdout/stderr, receipts ak ZIP konsève. Pa gen ekzekisyon nan preparasyon sa a. 
