#!/bin/bash
set -eu
cd "$(dirname "$0")"
[[ $# == 1 && $1 =~ ^[0-9]+$ && $1 -lt 2048 ]] || exit 2
sha256sum -c SOURCE_SHA256SUMS
s=$1
[[ ! -e results/$s.exit ]] || { echo "Existing result for $s; refusing duplicate" >&2; exit 3; }
set +e
(ulimit -v 393216; /usr/bin/time -f 'elapsed=%e RSS_KiB=%M exit=%x' -o "results/$s.time" timeout -k 5s 120s perl -Ilib catalan14_shard.pl "$s" 2048) >"results/$s.out" 2>"results/$s.err"
rc=$?
printf '%s\n' "$rc" >"results/$s.exit"
exit "$rc"
