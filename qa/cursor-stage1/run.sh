#!/usr/bin/env bash
set -euo pipefail
q=qa/cursor-stage1
out=evidence-cursor
mkdir "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
ulimit -v 3145728
git rev-parse HEAD > "$out/checked-head.txt"
test "$(cat "$out/checked-head.txt")" = "${GITHUB_SHA:-$(git rev-parse HEAD)}"
sha256sum -c "$q/sources.sha256"
sha256sum "$q"/* .github/workflows/stage1-cursor-memo-qa.yml $(awk '{print $2}' "$q/sources.sha256") > "$out/sources.txt"
patch --batch --fuzz=0 -o "$out/cursor.sv" rtl/pcal_gate_cursor_wide.sv < "$q/cursor.patch"
timeout -k 5s 30s node --max-old-space-size=256 "$q/verify.cjs" "$out" --prepare | tee "$out/vectors.log"
sha256sum -c - <<'EOF'
8cefdac6152e183aa751aa6e86b918bcd9b52b8f2e0b27de3d9c8e64aaed0f59  evidence-cursor/cursor.sv
090a0317d21b768a5b14bb1e11272bb9b1d761b6f52155e159fcdb525f3a35c8  evidence-cursor/gates.txt
309e9917ba29abf06be2bd7a76147d440919ecb980360c18741159ae7d21bda0  evidence-cursor/years.txt
EOF
iverilog -V > "$out/version.txt" 2>&1
node --version >> "$out/version.txt"
for mode in base memo; do
  src=(rtl/pcal_sauce_engine.sv rtl/pcal_sauce_engine_wide.sv rtl/pcal_choice_engine.sv rtl/pcal_year_engine_wide.sv "$q/tb.sv")
  if [[ "$mode" = base ]]; then src+=(rtl/pcal_gate_cursor_wide.sv); else src=(-DMEMO "${src[@]}" "$out/cursor.sv"); fi
  /usr/bin/time -v timeout -k 5s 60s iverilog -g2012 -s tb -o "$tmp/$mode.vvp" "${src[@]}" 2>&1 | tee "$out/$mode-compile.log"
  (cd "$out" && /usr/bin/time -v timeout -k 5s 240s vvp "$tmp/$mode.vvp") 2>&1 | tee "$out/$mode.log"
  grep -Fxq 'QA_DONE 6 2' "$out/$mode.log"
done
timeout -k 5s 30s node --max-old-space-size=256 "$q/verify.cjs" "$out" | tee "$out/result.json"
sha256sum -c "$out/sources.txt"
