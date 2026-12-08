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
pruefe_festgeschrieben CANONICAL_NAMES_LOCK.sha256
