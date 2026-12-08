#!/usr/bin/env bash
set -euo pipefail
# Die frühere Prüfung des festgeschriebenen Git-Objekts bleibt erhalten.
pruefe_festgeschrieben() {
  local erwartet pfad wirklich
  while read -r erwartet pfad; do
    [ -n "$erwartet" ] || continue
    wirklich="$(git cat-file blob "HEAD:$pfad" | sha256sum | cut -d' ' -f1)"
    if [ "$wirklich" != "$erwartet" ]; then
      printf '::error file=%s::Abweichung der kanonischen Namenssperre\n' "$pfad"
      return 1
    fi
  done < "$1"
}
# Die Rücknahme führt wieder die frühere strenge Prüfung am Arbeitsbaum aus.
pruefe_arbeitsbaum() {
  sha256sum --check --strict "$1"
}
# Die erneute Härtung übergibt dem alten Prüfer ausschließlich festgeschriebene Bytes.
pruefe_ueber_abzug() (
  set -euo pipefail
  local erwartet pfad abzug
  abzug="$(mktemp -d)"
  trap 'rm -rf -- "$abzug"' EXIT
  while read -r erwartet pfad; do
    [ -n "$erwartet" ] || continue
    if [[ ! "$erwartet" =~ ^[0-9a-f]{64}$ ]]; then
      printf '::error file=%s::Ungültiger Prüfwert\n' "$pfad"
      return 1
    fi
    git cat-file blob "HEAD:$pfad" > "$abzug/objekt" || return "$?"
    printf '%s  objekt\n' "$erwartet" > "$abzug/sperre"
    if ! (cd "$abzug" && pruefe_arbeitsbaum sperre >/dev/null); then
      printf '::error file=%s::Abweichung der kanonischen Namenssperre\n' "$pfad"
      return 1
    fi
  done < "$1"
)
pruefe_ueber_abzug CANONICAL_NAMES_LOCK.sha256
