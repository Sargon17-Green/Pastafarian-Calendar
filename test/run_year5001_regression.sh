#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage37-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази необхідно зберігати за межами робочого дерева." >&2
    exit 2
    ;;
esac

mkdir -p "$out"
test -z "$(ls -A "$out")"
scratch="$(mktemp -d)"

finish() {
  rc=$?
  trap - EXIT
  rm -rf -- "$scratch" || rc=1
  printf '%s\n' "$rc" > "$out/runner.exit"
  if ! (
    cd "$out"
    find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 |
      sort -z |
      xargs -0 sha256sum > manifest.sha256
  ); then
    rc=1
    printf '1\n' > "$out/runner.exit"
    (
      cd "$out"
      find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 |
        sort -z |
        xargs -0 sha256sum > manifest.sha256
    ) || true
  fi
  exit "$rc"
}
trap finish EXIT

git diff --exit-code
git diff --cached --exit-code
# Первісну прив’язку перевіряємо на зафіксованій історичній парі.
# Для поточного запуску додатково потрібні її походження й незмінні входи.
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
accepted=629c5376c8cf265b6238a3fce382ac3d99d10221
base=55edad4934825cbd0f96d9c966512b426c0a5fdc
git merge-base --is-ancestor "$accepted" HEAD
test "$(git rev-parse "$accepted^{tree}")" = fff257a8e60caecd5bd9806093ee2c0b8e10857e
test "$(git rev-parse "$accepted^")" = 6dffee70e53b3274edaf96f83012984c8a31414a
test "$(git rev-parse "$accepted^^")" = "$base"
git diff --quiet "$accepted^" "$accepted" -- src
git diff --quiet "$base" "$accepted" -- src
# Історичний і локалізований входи мають окремі обов’язкові контрольні суми.
languageBase=765503bcdc4d4d4194c410be8424ef55a45d362f
git merge-base --is-ancestor "$languageBase" HEAD
test "$(git rev-parse "$languageBase:src")" = 716a5bddc8154fea2a550a26b7f67cdddade9dde
test "$(git rev-parse HEAD:src)" = 0c5e7fecb79261ed4606852577c914aafc953691
git diff --quiet "$accepted" "$languageBase" -- test/stage37_discovery19_tests.chpl test/stage37_discovery19_audit.py test/run_checked_resource_gate.py test/run_stage37_tests.sh
test "$(git rev-parse HEAD:test/stage37_discovery19_tests.chpl)" = 21c2631a890e22fefa73c3f0d7f65c234a085148
test "$(git rev-parse HEAD:test/stage37_discovery19_audit.py)" = 2052241e83050ac1afa4c252c44749c6109e45e6
test "$(git rev-parse HEAD:test/run_checked_resource_gate.py)" = 8061cb3ea26fe3ff88333b2421698eef43a349e8
test "$(git rev-parse $languageBase:test/run_stage37_tests.sh)" = 6cc8b6d377229fe50125ecdc8946e25c641ccd4a
test "$(git rev-parse HEAD:test/run_stage37_tests.sh)" = c042d38c70a9fc75540d45e9d7c270315fafd577
# Заборонено зміни й вилучення старих модулів. Додані модулі також
# перевіряємо за точним повним деревом, уже випробуваним у Stage55.
test -z "$(git diff --name-only --diff-filter=a "$accepted" "$languageBase" -- src)"
test "$(git rev-parse "$languageBase:src")" = "$(git rev-parse 000032197edb304c9ee40cd572cc757238348e33:src)"
git diff --quiet "$languageBase^" "$languageBase" -- src
# Поточне дерево вже перевірено повністю, зокрема й усі нові модулі.
printf 'LEGACY=%s\nBASE=%s\nSRC_TREE=%s\n' "$accepted" "$base" "$(git rev-parse HEAD:src)" > "$out/lineage.txt"
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
git ls-files --others -- src test docs .github > "$out/untracked-inputs.txt"
if [[ -s "$out/untracked-inputs.txt" ]]; then
  echo "Виявлено невідстежувані файли серед входів регресії." >&2
  cat "$out/untracked-inputs.txt" >&2
  exit 1
fi

test "$(git rev-parse $languageBase:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = f48d82e49c1161393c1f221f7731f38b1d921272
test "$(git rev-parse HEAD:src/ExactMath.chpl)" = efb2c550b1f357b95e5c1a830018631cfdeb7452
test "$(git rev-parse HEAD:src/SourceLanguageCatalog.chpl)" = db904918fee34488fa5585afb9041a3f24808195
test "$(git rev-parse $languageBase:docs/STAGE36_DISCOVERY18_CONTRACT.md)" = 6b13d35434cbda2c864ba93d2ba0355230686b5c
test "$(git rev-parse HEAD:docs/STAGE36_DISCOVERY18_CONTRACT.md)" = 997eec98be7a28be4f5e66fb393828b42113ca2c

printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\nSOURCE_PARENT=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" "$(git rev-parse HEAD^)" \
  > "$out/source.txt"
printf '%s\n' 'YEAR5001_LINEAGE_AND_INPUTS=PASS' > "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2

set +e
timeout --kill-after=10s 180s chpl -M src -M test \
  test/stage37_discovery19_tests.chpl -o "$scratch/stage37" \
  > "$out/compile.log" 2>&1
compile_rc=$?
set -e
printf '%s\n' "$compile_rc" > "$out/compile.exit"
if [[ "$compile_rc" -ne 0 ]]; then
  printf 'STAGE_37_NATIVE_GATE=NOT_ACCEPTED\n'
  exit 1
fi

native_rc=0
for mode in structure api-first api-last; do
  set +e
  python3 test/run_checked_resource_gate.py \
    --label "STAGE37_$mode" \
    --stdout "$out/$mode.log" \
    --seconds 300 \
    --max-rss-kib 786432 \
    -- "$scratch/stage37" "--mode=$mode" \
    > "$out/$mode.resource-gate.log" 2>&1
  rc=$?
  set -e
  printf '%s\n' "$rc" > "$out/$mode.resource-gate.exit"
  if [[ "$rc" -ne 0 ]]; then
    native_rc=1
  fi
  case "$mode" in
    structure) marker='YEAR_5001_STRUCTURE_RESULT=PASS' ;;
    *) marker='YEAR_5001_API_RESULT=PASS' ;;
  esac
  if [[ "$rc" -eq 0 ]] && ! grep -Fxq "$marker" "$out/$mode.log"; then
    native_rc=1
  fi
done

if [[ "$native_rc" -ne 0 ]]; then
  printf 'STAGE_37_NATIVE_GATE=NOT_ACCEPTED\n'
  exit 1
fi

set +e
timeout --signal=TERM --kill-after=5s 30s \
  python3 -B test/stage37_discovery19_audit.py \
  "$out/structure.log" "$out/api-first.log" "$out/api-last.log" \
  src/SourceLanguageCatalog.chpl \
  > "$out/differential.log" 2>&1
audit_rc=$?
set -e
cat "$out/differential.log"
if [[ "$audit_rc" -ne 0 ]] || \
   ! grep -Fxq 'STAGE_37_CALENDAR_DATE_DIFFERENTIAL=PASS|targets=2|fields=10' "$out/differential.log"; then
  printf 'STAGE_37_NATIVE_GATE=NOT_ACCEPTED\n'
  exit 1
fi

printf 'STAGE_37_NATIVE_GATE=PASS\n'