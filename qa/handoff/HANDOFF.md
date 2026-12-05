# የምንጭ ኮድ ማስረከቢያ — የሙከራ ጥቅል

ይህ ጥቅል ለውስጣዊ ማረጋገጫ የተዘጋጀ ነው፤ የህዝብ ልቀት አይደለም። Ubuntu 24.04 x86_64፣ V 0.5.2 (7647ce1) እና C compiler ይጠቀሙ። የV ማውረጃ አድራሻና SHA-256 በpins.json ውስጥ አሉ።

~~~bash
sha256sum -c SHA256SUMS
test "$(v version)" = 'V 0.5.2 7647ce1'
root="$(pwd -P)"
cd "$root/consumer"
timeout --signal=KILL 120s v -path "$root/modules|@vlib" -o "$root/example" main.v
timeout --signal=KILL 120s "$root/example"
~~~

የሚጠበቀው መልእክት: `POST55_EXTERNAL_IMPORT_PASS FIELDS=5 CASES=1`።

API: `pastafari.calendar_date_spaghetti(calculation_day BigInt, target_day BigInt) !CalendarResult`። ሁለቱን ግቤቶች ከ signed-i64 በ `big_from_i64` ይፍጠሩ። አምስቱ መስኮች: year_number, cutlet_name, day_in_cutlet, month_name, day_in_month። የቀድሞ ማረጋገጫ 55 ጥንዶች፣ 275 መስኮች ብቻ ነው፤ ለሁሉም ግቤቶች፣ Windows/macOS ወይም SLA ዋስትና አይደለም። የጊዜ ገደብ የምሳሌ መቆጣጠሪያ ነው፤ የቀድሞ cgroup ሙከራን አይተካም። የpackage-manager ጭነት አልተፈተነም። የምንጭ v.mod እና LICENSE አልተቀየሩም፤ የስሪት/ፈቃድ ውሳኔና የህዝብ ልቀት ፈቃድ ቀርተዋል።
