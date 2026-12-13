#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
out="$RUNNER_TEMP/chapel-text"
mkdir "$out"
finish() {
  rc=$?
  trap - EXIT
  printf '%s\n' "$rc" > "$out/runner.exit"
  (cd "$out" && find . -type f ! -name manifest.sha256 -print0 | sort -z | xargs -0 sha256sum > manifest.sha256)
  exit "$rc"
}
trap finish EXIT
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\nSOURCE_PARENT=%s\nSRC_TREE=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" "$(git rev-parse HEAD^)" "$(git rev-parse HEAD:src)" > "$out/source.txt"
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test -z "$(git status --porcelain --untracked-files=all)"
test "$(git rev-parse HEAD:src)" = 0c5e7fecb79261ed4606852577c914aafc953691
base=765503bcdc4d4d4194c410be8424ef55a45d362f
git merge-base --is-ancestor "$base" HEAD
git diff --exit-code "$base" HEAD -- CANONICAL_NAMES_LOCK.sha256 test/fixtures
sha256sum -c CANONICAL_NAMES_LOCK.sha256 > "$out/catalog.log"
chpl --version > "$out/compiler.txt"
grep -Fxq 'chpl version 2.10.0' "$out/compiler.txt"
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
ulimit -v 4194304
check_file() {
  local file="$1" rc=0
  test "$(git rev-parse "$base:$file")" = "$2"
  test "$(git rev-parse "HEAD:$file")" = "$3"
  timeout --kill-after=5s 120s chpl --no-codegen -M src -M test "$file" > "$out/${file##*/}.log" 2>&1 || rc=$?
  printf '%s|%s|%s|%s\n' "$file" "$2" "$3" "$rc" >> "$out/checked.tsv"
  if [[ $rc != 0 ]]; then tail -c 2000 "$out/${file##*/}.log"; exit "$rc"; fi
}
check_file test/bounded_composition_cache_probe.chpl ecb703cef9c35d7ff38c9a7b4d8fe9560b9e135b e915fa0422a0bd4a0a2ef0f7ead0b5ac07cab03a
check_file test/calendar_date_api_probe.chpl facdd1c6c642ab429118e6823f7e97e3c5ff294f 88525f578b4e9394648de1c769949dbe65e5cc79
check_file test/discovery03_probe.chpl 34a45e90da296060dde1ac64f8f8d3f0bc7e1c5e f6011522079dab8f3a51c91c49f6f110204ffb3c
check_file test/stage04_tests.chpl a82da2934f02b21c09a0281dc0052303704d1220 1bf1332b4af1dd9502a771883a80290139af88af
check_file test/stage06_discovery03_tests.chpl e3eae7ac36ca348510ad6c1de30ef3693317fb7c 712d542a26116c3f1093658e5aea231d1825a445
check_file test/stage08_discovery04_tests.chpl f81a800670e8341e55d8409b01334ddf74f3f12a ab6f89e020bb7453976f79eb5bf7c683c5c33dbd
check_file test/stage09_patch04_tests.chpl a21616ebec2f421c505ad603dfa4d3b370fec52a ef829184edb99b3429b14d6c160020446f7bc9f3
check_file test/stage10_discovery05_tests.chpl 4bfadb3fe0ffd407c54f22605ecc65d5f0c0a01b 0a9d617fab9608070215309ccdb3caff12df7f1f
check_file test/stage11_patch05_tests.chpl 15caeb0ce1695cff4fcb1a7991db75373d3a4bcf 711e2524a3d1cf544989be1580b0e0af372116fd
check_file test/stage12_discovery06_tests.chpl 67b048aa3ccd23300204f83fca1552cf22976424 cf5180394b205d6b02a759a5870b9ac4f34b6671
check_file test/stage13_patch06_tests.chpl 4e57941f6c988285b64bd299c4110d7adea20337 2071fcc620f9843adbc78464cb59d090676475ad
check_file test/stage14_discovery07_tests.chpl 0ea5c81d223ca6b26dd432f2876c5bba4a8f2486 26c7ba21a19fe31ff588d6cb743f6b48a767fd2a
check_file test/stage15_patch07_tests.chpl 1c75d9d617c4cc09bab1c5a36d001dd6aded3a77 69c518736cd4b3c8b5b0f3140c9d47dac4553045
check_file test/stage16_discovery08_tests.chpl 97f0381249708f305990ce1c87ef9d0bd23e0690 e327c5c9df01cd94dfa6edc40e1414f061133a58
check_file test/stage17_patch08_tests.chpl 2313b06ab3a3493ba219e7a47e8b05aefa6882d4 62d57a76206023ebbdf9b5479cb80b1308734d6a
check_file test/stage18_discovery09_tests.chpl 687bee7b1d667f85fe58c9ec008397ab6e519a5f 0782a9badcb0f136e20056f730b1a882840b8efc
check_file test/stage19_patch09_tests.chpl d8ea94ffa0e9ca03e701c2fd9a776e633c4eed1b 282cb819b628b63340e05819af3f791e4f6fc21b
check_file test/stage20_discovery10_tests.chpl f165556acd1754ea31e7c732d0c939ba31012933 333b8488fb3c0961782b6311f09a72c095ff1218
check_file test/stage21_patch10_tests.chpl 52d912de373308c78eac149e609d0d2c0422c2eb 3d6c467aca45ad3de891c621be1cfe5750988dc1
check_file test/stage22_discovery11_tests.chpl d4c96596d377e071bec9eb206b2298fd2850866f 1f8a87c69098f832c0e1b63c84f59a962c4cd126
check_file test/stage23_patch11_tests.chpl 3f352a0dc13abfaf476db8725ada8367634299e6 c96bf7d62dc58b61ca6cc7c7c98147aaf4b4dace
check_file test/stage24_discovery12_tests.chpl cf144c6ec020b90f411b573d0c0c9eb31379ddc4 e39fbfe31cd1a694bbf69fe2f9bc65edf8bbbc76
check_file test/stage25_patch12_tests.chpl 9cbe0b2eed01526927ded2e8c58bfceceb1fb104 bf1d5db2b7c51b3689af1c0dfbafd52bceec4c99
check_file test/stage26_discovery13_tests.chpl dd5a7cf1b8249de385d734f35f54a94367a980ab f70841491f89828c55a83a972b5a4c5207b6bd21
check_file test/stage27_patch13_tests.chpl 320d81ded96a37d72c0b7a63a658c60d94f02bbc b0d0be31247110fee47398e0d815e6f8b99a171f
check_file test/stage28_discovery14_tests.chpl 406a083cd0314758192611adca2cb603314efb97 94da5ff75724a540a8c9a0abaa4aaf53e9330ae9
check_file test/stage37_discovery19_tests.chpl 0a715673b54fd64bae27b98e6ae9cde25e28c0e5 21c2631a890e22fefa73c3f0d7f65c234a085148
check_file test/weaving_adapter_finite.chpl f8220b38f6cf361817566daf020fe47265aa202e 9e52ce015186b767d5d00986619cc6aa07ecd043
check_file test/weaving_canonical_selected_rank.chpl ca4280a19e6513e5b5c4b212b67894226db54201 cdcca6054cb48e6dc1c3955d459455c4f94b2476
check_file test/weaving_native_adjoint_probe.chpl 86fe6328facac348112c8b04b68470e3ea51a958 dce390d728ded136e5d8fd6d689e61f00a1301d1
check_file test/weaving_native_polynomial_probe.chpl fa27ba05ebfe722aabc38491922ce92c35bea34e ebc450fd0605460318b02ace804132f5bf4039d8
check_file test/weaving_native_prefix_rank_probe.chpl d2988ebffe505505d07f5fd462ad9fb59424b854 2976a7a1b6088e1c8856fb68e2f484e9ad4934ff
check_file test/year_boundary_probe.chpl 20b03046ddb8216457bf0e5e9c0fd7510106438a d9438537d7292fc32bef6338a77c7d102f239400
test "$(wc -l < "$out/checked.tsv")" = 33
echo 'STAGE55_TEXT_CHAPEL=PASS|files=33'
