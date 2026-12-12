#!/usr/bin/env bash
# Verify the accepted Stage26 ancestry before any Stage27-dependent work.
set -euo pipefail
test "$GITHUB_EVENT_NAME" = push
test "$GITHUB_REF" = 'refs/heads/Fortran+English'
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
base=9713125b040a0e99cd5d645b3130eb06a5d18001
tested=1f4e78127e8faaea5d1264c7c9559a1f9a077ff1
test "$(git show -s --format=%P HEAD)" = "$base"
test "$(git rev-parse "$base^{tree}")" = '3267d1ec274829e184789f4dd9741e6cd74abc2d'
test "$(git show -s --format=%P "$base")" = "$tested"
test "$(git rev-parse "$tested^{tree}")" = 'c0443fe4f13a45a0bc30fed42a03bab1a5c78817'
test "$(git rev-parse HEAD:test/STAGE26_DISCOVERY13_ACCEPTANCE.md)" = 'dd433aaa56f185a8fa21235406698055a28739d9'
git diff --exit-code "$tested" HEAD -- src/discovery13_biased_selector.f90 test/stage26_discovery13.f90 \
  test/STAGE26_DISCOVERY13_CONTRACT.md test/stage26_discovery13_oracle.py
git diff --exit-code "$base" HEAD -- test/STAGE26_DISCOVERY13_ACCEPTANCE.md .github/workflows/canonical-names-lock.yml
field() {
  local key=$1 value=$2
  test "$(grep -c "^$key=" DEVELOPMENT_STAGE.md)" = 1
  grep -Fxq "$key=$value" DEVELOPMENT_STAGE.md
}
field CURRENT_STAGE 27
field CURRENT_KIND PATCH
field CURRENT_PATCH 13
field LAST_COMPLETED_STAGE 26
field EXPECTED_REPOSITORY_STATE PATCH13_NATIVE_PENDING
field CANONICAL_STAGE26_STATUS ACCEPTED_NATIVE_OBSERVATION
field CANONICAL_STAGE26_ACCEPTANCE ACCEPTED_NATIVE_OBSERVATION
field CANONICAL_STAGE26_NATIVE PASS
field CANONICAL_STAGE26_TESTED_SHA "$tested"
field CANONICAL_STAGE26_ACCEPTANCE_BLOB dd433aaa56f185a8fa21235406698055a28739d9
field CANONICAL_STAGE27_STATUS IMPLEMENTED_NATIVE_PENDING
field CANONICAL_STAGE27_ACCEPTANCE NOT_ACCEPTED
field CANONICAL_STAGE27_PREREQUISITE_TESTED_SHA "$tested"
field CANONICAL_STAGE27_PREREQUISITE_ACCEPTANCE_COMMIT "$base"
field CANONICAL_STAGE27_PREREQUISITE_ACCEPTANCE_BLOB dd433aaa56f185a8fa21235406698055a28739d9
field CANONICAL_STAGE27_STAGE01_FULL_ACCEPTANCE NOT_ACCEPTED
