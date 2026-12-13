#!/usr/bin/env bash
# تجميع فقط من ملفات ثابتة. لا حساب للتقويم ولا توليد لتوقعات الاختبارات.
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(dirname "$0")/.."
out=${1:?يلزم مجلد جديد للنواتج}
mkdir -- "$out"
sha256sum -c qa/false_foundation_inputs.sha256
g=test/canonical
t=test/stage01_tests.false
base=src/canonical/bootstrap.false
cat src/bigint.false test/normative_reference.false > "$out/reference"
cat "$out/reference" "$g/neutral.false" > "$out/original"
cat "$out/reference" "$base" > "$out/patched"
cat "$g/neutral.false" "$g/isolation.false" > "$out/isolation.false"
cat "$g/neutral.false" "$g/depth.false" > "$out/depth.false"
cat "$base" "$g/isolation.false" > "$out/fixed_isolation.false"
cat src/source_language_catalog.false "$g/catalog.false" > "$out/catalog.false"
{
  cat "$out/original"
  sed -n '1,16p;164,182p' "$t"
  cat "$g/drain.false"
} > "$out/old_shell.false"
{
  cat "$out/patched"
  sed -n '1,16p;164,182p' "$t"
  cat "$g/drain.false"
} > "$out/fixed_shell.false"
{
  cat "$out/original"
  sed -n '1,50p;71,147p' "$t"
  cat "$g/drain.false"
} > "$out/small.false"
{
  cat "$out/original"
  sed -n '1,16p;148,156p' "$t"
  cat "$g/drain.false"
} > "$out/year.false"
{
  cat "$out/patched"
  sed -n '1,16p' "$t"
  cat "$g/crossing.false" "$g/drain.false"
} > "$out/crossing.false"
{
  cat "$out/patched"
  sed -n '1,16p;157,163p' "$t"
  cat "$g/drain.false"
} > "$out/full.false"
cat src/bigint.false "$g/gap_read.false" "$g/gap_roundtrip.false" > "$out/roundtrip.false"
cat "$out/patched" "$g/gap_read.false" "$g/gap_segment.false" > "$out/segment.false"
cp "$g/io.false" "$out/io.false"
{
  cat src/bigint.false
  sed -n '1,517p' test/normative_reference.false
  cat "$g/gap_lookup.false"
  sed -n '531,$p' test/normative_reference.false
  cat "$g/gap_read.false" "$g/gap_load.false" "$base"
  sed -n '1,16p' "$t"
} > "$out/preloaded"
cat "$out/preloaded" "$g/gap_proof.false" "$g/drain.false" > "$out/proof.false"
{
  cat "$out/preloaded"
  sed -n '148,155p' "$t"
  cat "$g/year_detail.false"
  sed -n '156p' "$t"
  cat "$g/drain.false"
} > "$out/verified_year.false"
{
  cat "$out/preloaded"
  sed -n '157,162p' "$t"
  cat "$g/fields.false"
  sed -n '163p' "$t"
  cat "$g/drain.false"
} > "$out/verified_fields.false"
cat "$out/preloaded" "$g/gap_walk.false" "$g/drain.false" > "$out/verified_walk.false"
cat "$out/preloaded" "$g/structure.false" "$g/drain.false" > "$out/structure.false"
cat "$out/preloaded" "$g/structure_prefix.false" > "$out/prefix.false"
{
  cat "$out/preloaded"
  sed -n '1,24p' "$g/structure_prefix.false"
  cat "$g/prefix_end.false"
} > "$out/counts.false"
{
  sed '/{ التأسيس المعياري المعزول/,$d' "$out/preloaded"
  cat "$g/length_counter.false" "$base"
  sed -n '1,16p' "$t"
} > "$out/counter"
sed 's/z;422j;!\^1_j;!/z;422j;!/' "$out/counter" > "$out/counter_live"
cat "$out/counter" "$g/length_check.false" "$g/drain.false" > "$out/dp_small.false"
cat "$out/counter" "$g/length_large.false" "$g/drain.false" > "$out/dp_rank.false"
cat "$out/counter_live" "$g/structure_load.false" "$g/length_choose.false" > "$out/dp_choose.false"
cat "$out/counter_live" "$g/length_inverse.false" "$g/drain.false" > "$out/dp_inverse.false"
{
  cat src/bigint.false
  sed -n '1,1543p' test/normative_reference.false
  cat "$g/weave_product.false"
  sed -n '1583,1888p' test/normative_reference.false
  cat "$g/weave_small.false"
  sed -n '1920,$p' test/normative_reference.false
  cat "$base"
  sed -n '1,16p' "$t"
} > "$out/packed"
cat "$out/packed" "$g/weave_check.false" "$g/drain.false" > "$out/weave.false"
{
  sed -n '1,1150p' test/normative_reference.false
  printf '%s\n' ' [d;37=]['
  sed -n '1152,1543p' test/normative_reference.false
} > "$out/row_start"
{
  cat src/bigint.false "$out/row_start"
  sed -n '/^{ 129: ضرب وجمع بالتفاف/,$p' "$out/packed"
  cat "$g/weave_first.false" "$g/drain.false"
} > "$out/weave_first.false"
cat "$out/counter_live" "$g/structure_load.false" "$g/month_names.false" > "$out/names.false"
{
  sed '/{ التأسيس المعياري المعزول/,$d' "$out/packed"
  cat "$g/weave_enumerate.false" "$base"
  sed -n '1,16p' "$t"
  cat "$g/weave_order.false" "$g/drain.false"
} > "$out/weave_order.false"
{
  cat src/bigint.false
  sed -n '1,517p' test/normative_reference.false
  cat "$g/gap_lookup.false"
  sed -n '531,1015p' test/normative_reference.false
  cat "$g/length_route.false"
  sed -n '1020,1543p' test/normative_reference.false
  cat "$g/weave_product.false"
  sed -n '1583,1888p' test/normative_reference.false
  cat "$g/weave_small.false"
  sed -n '1920,$p' test/normative_reference.false
  cat "$g/gap_read.false" "$g/gap_load.false" "$g/length_counter.false" "$base"
  sed -n '1,16p' "$t"
} > "$out/connected_base"
{
  cat "$out/connected_base"
  sed -n '1,27p' "$g/structure_prefix.false"
  cat "$g/connected_end.false"
} > "$out/connected.false"
{
  sed '/{ التأسيس المعياري المعزول/,$d' "$out/packed"
  cat "$g/weave_wave.false" "$g/weave_resume.false" "$base"
  sed -n '1,16p' "$t"
} > "$out/wave_base"
{
  cat "$out/wave_base"
  printf '%s\n' '0q:160v:'
  cat "$g/weave_transfer.false"
} > "$out/wave_start.false"
{
  cat "$out/wave_base"
  printf '%s\n' '161q:277v:'
  cat "$g/weave_transfer.false"
} > "$out/wave_resume.false"
{
  cat src/bigint.false
  sed -n '1,1146p' test/normative_reference.false
  printf '%s\n' ' n;4494=~["طول مختلف"0 0/]?399n:'
  sed -n '1147,1150p' test/normative_reference.false
  printf '%s\n' ' [d;34>]['
  sed -n '1152,1543p' test/normative_reference.false
  sed -n '/^{ 129: ضرب وجمع بالتفاف/,$p' "$out/wave_base"
  sed -n '1,13p' "$g/weave_transfer.false"
  cat "$g/weave_match.false" "$g/drain.false"
} > "$out/wave_match.false"
{
  cat "$out/wave_base"
  printf '%s\n' '278q:750v:'
  cat "$g/weave_transfer.false"
} > "$out/wave_next.false"
{
  cat src/bigint.false
  sed -n '1,1146p' test/normative_reference.false
  printf '%s\n' ' n;4494=~["طول مختلف"0 0/]?872n:'
  sed -n '1147,1150p' test/normative_reference.false
  printf '%s\n' ' [d;30>]['
  sed -n '1152,1543p' test/normative_reference.false
  sed -n '/^{ 129: ضرب وجمع بالتفاف/,$p' "$out/wave_base"
  sed -n '1,13p' "$g/weave_transfer.false"
  sed -n '2s/4j;!/8j;!/;1,16p' "$g/weave_match.false"
  cat "$g/weave_last.false"
  sed -n '17,20p' "$g/weave_match.false"
  printf '%s\n' '750l;!x;7j;!^1_j;!' '"ثبتت المجاميع والمعاملات والفروق السبعة"'
  cat "$g/drain.false"
} > "$out/wave_last.false"
{
  sed '/{ التأسيس المعياري المعزول/,$d' "$out/wave_base"
  cat "$g/weave_reverse.false" "$base"
  sed -n '1,16p' "$t"
  sed -n '1,14p' "$g/weave_transfer.false"
  cat "$g/weave_back.false"
  sed -n '26,41p' "$g/weave_transfer.false"
  printf '%s\n' ' 33,10,i;g;!y:i;1+g;!u:' ' ]?' ']#' 'z;b:y;a;!37a;!u;a;!t;a;!b;148o;!n:n;1_j;!' 'k;1_j;!§z;j;!' '[z;0>][%z;1-z:]#§0j;!'
} > "$out/wave_back.false"
{
  cat "$out/wave_base"
  printf '%s\n' '751q:1000v:'
  cat "$g/weave_transfer.false"
} > "$out/wave_thousand.false"
{
  sed '/{ التأسيس المعياري المعزول/,$d' "$out/wave_base"
  cat "$g/weave_reverse.false" "$base"
  sed -n '1,16p' "$t"
  sed -n '1,14p' "$g/weave_transfer.false"
  sed -n '1,7p' "$g/weave_back.false" | sed 's/^750q:/1000q:/;s/\[q;0>\]/[q;750>]/'
  printf '%s\n' ']#' 'q;750j;!q;v:'
  sed -n '26,43p' "$g/weave_transfer.false"
} > "$out/wave_return.false"
(cd "$out" && sha256sum *.false > programs.sha256)
