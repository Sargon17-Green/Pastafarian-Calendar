#!/usr/bin/env bash
# Die erneute Sprachangabe verwendet den erhaltenen Rücknahmeweg.
set -euo pipefail
[ "$#" -eq 1 ] || { echo 'Eine Eingabedatei ist erforderlich.' >&2; exit 1; }
ordner=$(cd -- "$(dirname -- "$0")" && pwd)
alt=$(git show b93ba0b9e4e15ba8fa7903b8bff827763b39507c:DEVELOPMENT_STAGE.md | sed -n 's/^NATURAL_LANGUAGE=//p')
pruefwert=$(printf '%s' "$alt" | sha256sum | cut -d' ' -f1)
[ "$pruefwert" = a6dd94881c7a29f82517fe9048ace3f7f12798b23d62372e41963b80c9f4546d ] || { echo 'Überlieferte Sprachangabe stimmt nicht überein.' >&2; exit 1; }
bash "$ordner/sprachangabe_zuruecknehmen.sh" "$1" | awk '
  { print }
  /^PROGRAMMING_LANGUAGE=APL$/ { print "NATURAL_LANGUAGE=Deutsch" }
'
