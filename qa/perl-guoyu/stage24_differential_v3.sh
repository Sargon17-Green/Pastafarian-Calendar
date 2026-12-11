#!/usr/bin/env bash
set -euo pipefail

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PERL=${PERL:-perl}
TIMEOUT_SECONDS=${TIMEOUT_SECONDS:-120}
MEMORY_LIMIT_KIB=${MEMORY_LIMIT_KIB:-393216}

ulimit -v "$MEMORY_LIMIT_KIB"

extract() {
  local field=$1
  sed -n "s/.*${field}=\\([0-9][0-9]*\\).*/\\1/p" | head -n 1
}

profiles=(
  "20 20 20"
  "15 15 15 15"
  "8 8 8 8 8 8"
  "4 4 4 4 4 4 4 4 4 4"
)

for profile in "${profiles[@]}"; do
  candidate=$(timeout -k 5s "${TIMEOUT_SECONDS}s" "$PERL" "$HERE/stage24_layered_count_v3.pl" count $profile)
  reference=$(timeout -k 5s "${TIMEOUT_SECONDS}s" "$PERL" "$HERE/stage24_forward_sortmerge.pl" count $profile)

  candidate_count=$(printf '%s\n' "$candidate" | extract COUNT)
  reference_count=$(printf '%s\n' "$reference" | extract COUNT)
  candidate_states=$(printf '%s\n' "$candidate" | extract STATES)
  reference_states=$(printf '%s\n' "$reference" | extract REACHABLE_STATES)
  candidate_edges=$(printf '%s\n' "$candidate" | extract EDGES)
  reference_edges=$(printf '%s\n' "$reference" | extract EDGES)

  [[ -n "$candidate_count" && "$candidate_count" == "$reference_count" ]] || {
    printf 'DIFFERENTIAL_FAIL PROFILE=%s CANDIDATE=%s REFERENCE=%s\n' "$profile" "$candidate_count" "$reference_count" >&2
    exit 1
  }
  [[ "$candidate_states" == "$reference_states" && "$candidate_edges" == "$reference_edges" ]] || {
    printf 'STRUCTURE_FAIL PROFILE=%s CANDIDATE_STATES=%s REFERENCE_STATES=%s CANDIDATE_EDGES=%s REFERENCE_EDGES=%s\n' \
      "$profile" "$candidate_states" "$reference_states" "$candidate_edges" "$reference_edges" >&2
    exit 1
  }
  printf 'DIFFERENTIAL_PASS PROFILE=%s COUNT=%s STATES=%s EDGES=%s\n' \
    "$profile" "$candidate_count" "$candidate_states" "$candidate_edges"
done
