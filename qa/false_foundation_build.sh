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
(cd "$out" && sha256sum *.false > programs.sha256)
