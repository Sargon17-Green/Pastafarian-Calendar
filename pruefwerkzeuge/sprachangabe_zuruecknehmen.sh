#!/usr/bin/env bash
# Die Sprachangabe wird mittelbar zurückgenommen; alle anderen Angaben bleiben erhalten.
set -euo pipefail
[ "$#" -eq 1 ] || { echo 'Eine Eingabedatei ist erforderlich.' >&2; exit 1; }
awk '
  /^PROGRAMMING_LANGUAGE=APL$/ { anker++ }
  /^NATURAL_LANGUAGE=/ { sprache++; next }
  { print }
  END { if (anker != 1 || sprache > 1) exit 1 }
' "$1"
