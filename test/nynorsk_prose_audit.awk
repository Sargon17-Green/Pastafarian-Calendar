# Kontroller nynorsk i kommentarar, testetikettar, testmeldingar og arbeidsflytnamn.
BEGIN { bad=0 }

function sjekk(tekst, kategori, liten) {
    liten=tolower(tekst)
    gsub(/[^[:space:]]+[.]awk/, "", liten)
    gsub(/[^[:space:]]+[.]md/, "", liten)
    gsub(/[^[:space:]]+[.]yml/, "", liten)
    if (liten ~ /(^|[^[:alpha:]])(the|and|with|without|only|must|should|can|will|when|where|what|which|that|this|these|those|large|small|short|wide|forward|backward|boundary|transition|original|expected|actual|independent|digit|digits|rejection|acceptance|wrap|failure|success|native|verify|canonical|names|lock|run|build|source|language|catalog|frozen|month|day|year|count|rank|value|error|invalid|missing|ready|failed|implementation|production|result|input|output|file|path|number|first|last|new|old|next|previous|above|below|greater|less|exact|integer|decimal|positive|negative|zero|one|two|three|four|five|six|seven|eight|nine|ten|positional|oracle|checked|verified|stream|limit|modulus|square|cube|power|draws|formula|weighted|rational|symbolic|upper|lower|maximum|minimum|direct|arbitrary|precision|is|are|was|were|does|did|has|have|had)([^[:alpha:]]|$)/) {
        printf("FEIL | engelsk uttrykk i %s: %s:%d | %s\n",kategori,FILENAME,FNR,tekst)
        bad++
    }
}

{
    if ($0 ~ /^[[:space:]]*#/) sjekk($0,"kommentar")

    if ($0 ~ /(expect_exact|check_bi|check_native|check_text)\("/) {
        tekst=$0
        sub(/^.*(expect_exact|check_bi|check_native|check_text)\("/,"",tekst)
        sub(/".*$/,"",tekst)
        sjekk(tekst,"testetikett")
    }

    if ($0 ~ /print[[:space:]]*\(["\x27]/) {\n        tekst=$0\n        sub(/^.*print[[:space:]]*\(["\x27]/,"",tekst)\n        sub(/["\x27].*$/,"",tekst)\n        sjekk(tekst,"testmelding")\n    }\n\n    if ($0 ~ /ValueError\(["\x27]/) {\n        tekst=$0\n        sub(/^.*ValueError\(["\x27]/,"",tekst)\n        sub(/["\x27].*$/,"",tekst)\n        sjekk(tekst,"feilmelding")\n    }\n\n    if ($0 ~ /printf[[:space:]]+"/)
        tekst=$0
        sub(/^.*printf[[:space:]]+"/,"",tekst)
        sub(/".*$/,"",tekst)
        sjekk(tekst,"testmelding")
    }

    if ($0 ~ /^[[:space:]]*(-[[:space:]]*)?name:[[:space:]]*/) {
        tekst=$0
        sub(/^.*name:[[:space:]]*/,"",tekst)
        gsub(/["']/,"",tekst)
        sjekk(tekst,"arbeidsflytnamn")
    }

    if ($0 ~ /echo[[:space:]]+"/) {
        tekst=$0
        sub(/^.*::/,"",tekst)
        sub(/".*$/,"",tekst)
        sjekk(tekst,"arbeidsflytmelding")
    }
}

END {
    if (bad==0) print "OK | ingen engelske uttrykk i kontrollert prosjektprosa"
    exit(bad==0?0:1)
}
