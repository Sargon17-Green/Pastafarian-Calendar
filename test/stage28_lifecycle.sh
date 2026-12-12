#!/usr/bin/env bash
# Stage28 requires the complete accepted Stage26 and Stage27 ancestry.
set -euo pipefail
test "$GITHUB_EVENT_NAME" = push
test "$GITHUB_REF" = 'refs/heads/Fortran+English'
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
base=9713125b040a0e99cd5d645b3130eb06a5d18001
tested=1f4e78127e8faaea5d1264c7c9559a1f9a077ff1
tested27=b40e089909fd5c43997eac4a9c2d255cab517bed
accepted27=8b03d6e7350af9590878c524dbb1280730fd5c59
test "$(git show -s --format=%P HEAD)" = "$accepted27"
test "$(git rev-parse "$accepted27^{tree}")" = 'caa5557e065bced8f6589a5ddf9399bf10f77744'
test "$(git show -s --format=%P "$accepted27")" = "$tested27"
git diff --exit-code "$accepted27" HEAD -- test/STAGE27_PATCH13_ACCEPTANCE.md test/stage27_lifecycle.sh
test "$(git rev-parse "$tested27^{tree}")" = 'f00121323b75526e3e15eee73c9713a34ab4a86d'
test "$(git show -s --format=%P "$tested27")" = "$base"
test "$(git rev-parse HEAD:test/STAGE27_PATCH13_ACCEPTANCE.md)" = '59e75506d81e484093216e441f1a17130f3b299a'
git diff --exit-code "$tested27" HEAD -- src/patch13_directional_selector.f90 test/stage27_patch13.f90 \
  test/STAGE27_PATCH13_CONTRACT.md test/stage27_patch13_oracle.py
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
field CURRENT_STAGE 28
field CURRENT_KIND DISCOVERY
field CURRENT_DISCOVERY 14
field LAST_COMPLETED_STAGE 27
field EXPECTED_REPOSITORY_STATE DISCOVERY14_EXPECTED_RED_PENDING
field CANONICAL_STAGE26_STATUS ACCEPTED_NATIVE_OBSERVATION
field CANONICAL_STAGE26_ACCEPTANCE ACCEPTED_NATIVE_OBSERVATION
field CANONICAL_STAGE26_NATIVE PASS
field CANONICAL_STAGE26_TESTED_SHA "$tested"
field CANONICAL_STAGE26_ACCEPTANCE_BLOB dd433aaa56f185a8fa21235406698055a28739d9
field CANONICAL_STAGE27_STATUS ACCEPTED_NATIVE_PATCH
field CANONICAL_STAGE27_ACCEPTANCE ACCEPTED_NATIVE_PATCH
field CANONICAL_STAGE27_NATIVE PASS
field CANONICAL_STAGE27_TESTED_SHA "$tested27"
field CANONICAL_STAGE27_TESTED_TREE f00121323b75526e3e15eee73c9713a34ab4a86d
field CANONICAL_STAGE27_TESTED_PARENT "$base"
field CANONICAL_STAGE27_ACCEPTANCE_RECORD test/STAGE27_PATCH13_ACCEPTANCE.md
field CANONICAL_STAGE27_ACCEPTANCE_BLOB 59e75506d81e484093216e441f1a17130f3b299a
field CANONICAL_STAGE27_PREREQUISITE_TESTED_SHA "$tested"
field CANONICAL_STAGE27_PREREQUISITE_ACCEPTANCE_COMMIT "$base"
field CANONICAL_STAGE27_PREREQUISITE_ACCEPTANCE_BLOB dd433aaa56f185a8fa21235406698055a28739d9
field CANONICAL_STAGE27_STAGE01_FULL_ACCEPTANCE NOT_ACCEPTED
field CANONICAL_STAGE28_STATUS IMPLEMENTED_NATIVE_PENDING
field CANONICAL_STAGE28_ACCEPTANCE NOT_ACCEPTED
field CANONICAL_STAGE28_PREREQUISITE_TESTED_SHA "$tested27"
field CANONICAL_STAGE28_PREREQUISITE_ACCEPTANCE_COMMIT "$accepted27"
field CANONICAL_STAGE28_PREREQUISITE_ACCEPTANCE_BLOB 59e75506d81e484093216e441f1a17130f3b299a
field CANONICAL_STAGE28_STAGE01_FULL_ACCEPTANCE NOT_ACCEPTED
