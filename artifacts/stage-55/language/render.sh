#!/usr/bin/env bash
# நாட்காட்டிக் கணக்கு இல்லை. உறைந்த கோப்புகளின் மொழிப் பிரதியைப் புதிய அடைவில் மட்டும் உருவாக்குக.
set -euo pipefail
export LC_ALL=C
here=$(cd -- "$(dirname -- "$0")" && pwd -P)
root=$(cd -- "$here/../../.." && pwd -P)
cd "$root"
locks=artifacts/stage-55/final-audit/locks.txt
[[ $(git hash-object "$locks") == 063684309210b53344b4a3142407c0667d458166 ]]
out=$(mktemp -d)
printf 'தனிப்பிரதி %s\n' "$out"
files=0
lines=0
while IFS=$'\t' read -r path old new n; do
  [[ "$path" =~ ^(sql/|artifacts/stage-23/)[a-zA-Z0-9_./-]+$ && "$path" != *..* ]]
  [[ "$n" =~ ^[1-9][0-9]*$ && ! -e "$out/$path" ]]
  grep -Fqx "$old $path" "$locks"
  [[ $(git hash-object "$path") == "$old" ]]
  mkdir -p -- "$out/$(dirname -- "$path")"
  awk -v f="$path" -v need="$n" -F '\t' '
    NR==FNR {
      if ($1==f) {
        if (NF!=3 || $2!~/^[1-9][0-9]*$/ || $2 in r) exit 2
        r[$2]=$3
      }
      next
    }
    FNR in r {
      if (f~/\.sql$/ && ($0!~/^[ ]*--/ || r[FNR]!~/^[ ]*--/)) exit 3
      if (f~/\.py$/ && (FNR!=1 || $0!~/^""".*"""$/ || r[FNR]!~/^""".*"""$/)) exit 4
      print r[FNR]
      count++
      next
    }
    {print}
    END {if (count!=need || length(r)!=need) exit 5}
  ' "$here/lines.tsv" "$path" > "$out/$path"
  [[ $(git hash-object "$out/$path") == "$new" && $(git hash-object "$path") == "$old" ]]
  files=$((files+1))
  lines=$((lines+n))
done < "$here/objects.tsv"
[[ $files == 30 && $lines == 141 && $(wc -l < "$here/lines.tsv") == 141 ]]
printf 'சரிபார்த்த கோப்புகள் %d, மாற்றிய குறிப்புகள் %d\n' "$files" "$lines"
