#!/usr/bin/env bash
# يشغّل برنامجاً واحداً. لا ينفذ اختبارات متسلسلة ولا يقرر القبول.
set -euo pipefail
export LC_ALL=C.UTF-8
root=$(cd "$(dirname "$0")/.." && pwd)
exe=$(realpath -- "${1:?يلزم مسار المفسر المثبت}")
dir=${2:?يلزم مجلد التجميع}
name=${3:?يلزم اسم البرنامج}
out=${4:-$name}
input=/dev/null
if [[ $# -eq 5 ]]; then input=$(realpath -- "$5"); fi
[[ $out =~ ^[a-z][a-z0-9_]*$ ]]
case "$name" in
  year|crossing|full|segment|verified_year|verified_fields|verified_walk|prefix|counts|dp_rank|dp_choose|dp_inverse|weave_first|weave_order|names|connected|wave_start|wave_resume|wave_match|wave_next|wave_last|wave_back|wave_thousand|wave_return) limit=600 ;;
  isolation|depth|fixed_isolation|catalog|old_shell|fixed_shell|small|io|roundtrip|proof|structure|dp_small|weave) limit=60 ;;
  *) exit 96 ;;
esac
printf '%s  %s\n' a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f "$exe" | sha256sum -c -
case "$name" in
  verified_year|verified_fields|verified_walk|structure|prefix|counts|dp_rank|dp_small|connected)
    (cd "$root" && sha256sum -c qa/false_foundation_inputs.sha256 && sha256sum -c evidence/false_foundation_gaps_20261213.sha256)
    cmp "$input" "$root/evidence/false_foundation_gaps_20261213.in" ;;
  dp_choose|dp_inverse|weave_first|names|wave_start|wave_resume|wave_match|wave_next|wave_last|wave_back|wave_thousand|wave_return)
    (cd "$root" && sha256sum -c qa/false_foundation_inputs.sha256 && sha256sum -c evidence/false_foundation_gaps_20261213.sha256 && sha256sum -c evidence/false_foundation_transfers_20261213.sha256)
    gap="$root/evidence/false_foundation_gaps_20261213.in"
    counts="$root/evidence/false_foundation_counts_20261213.in"
    lengths="$root/evidence/false_foundation_lengths_20261213.in"
    case "$name" in
      dp_choose|names) cmp "$input" <(cat "$gap" "$counts") ;;
      dp_inverse) cmp "$input" <(cat "$gap" "$lengths") ;;
      wave_resume|wave_match|wave_next|wave_last|wave_back|wave_thousand|wave_return)
        (cd "$root" && sha256sum -c evidence/false_foundation_wave_20261213.sha256)
        first="$root/evidence/false_foundation_wave_160.in"
        second="$root/evidence/false_foundation_wave_277.in"
        third="$root/evidence/false_foundation_wave_750.in"
        case "$name" in
          wave_resume) cmp "$input" <(cat "$lengths" "$first") ;;
          wave_match) cmp "$input" <(cat "$lengths" "$first" "$second") ;;
          wave_next) cmp "$input" <(cat "$lengths" "$second") ;;
          wave_return) cmp "$input" <(cat "$lengths" "$root/evidence/false_foundation_wave_1000.in") ;;
          wave_last|wave_back|wave_thousand) cmp "$input" <(cat "$lengths" "$third") ;;
        esac ;;
      weave_first|wave_start) cmp "$input" "$lengths" ;;
    esac ;;
esac
cd -- "$dir"
cmp programs.sha256 "$root/qa/false_foundation_programs.sha256"
sha256sum -c programs.sha256
set -C
ulimit -v 2097152
ulimit -c 0
ulimit -f 4096
TIMEFORMAT='%3R %3U %3S'
date -u +%FT%T.%NZ > "$out.utc"
set +e
{ time env -i LC_ALL=C.UTF-8 /usr/bin/timeout --kill-after=5s "${limit}s" "$exe" -e "$name.false" < "$input" > "$out.stdout" 2> "$out.stderr"; } 2> "$out.time"
code=$?
set -e
date -u +%FT%T.%NZ >> "$out.utc"
printf '%s\n' "$code" > "$out.exit"
exit "$code"
