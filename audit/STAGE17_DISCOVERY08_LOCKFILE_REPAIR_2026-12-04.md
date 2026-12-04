# DISCOVERY08 reconstruction: CI lockfile repair — 2026-12-04
PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
PARENT_SHA=b45946fc77a66bcc9c6db73a6a90ac38af2eb154
STATUS=QA_REPAIR_PENDING_NATIVE

Exact parent run 47383304340 / job 145216874959 completed failure. Checkout exact SHA; archive 15864067701 downloaded, 753 bytes, SHA256 2846879ac8bfff86468a276866c2070c05b2a089263b5061abc3faebad111c5a matches API and upload log, CRC 4/4, exact identity, exit 101, empty stdout. stderr: cannot create Cargo.lock because --locked was passed. This is dependency-resolution failure before compilation and not an expected algorithm RED. Parent Stage16 regression job 145216873850 succeeded with initial cargo test without --locked; log oracle 720 ranks + 14 wraps.

Repair: allow first bounded cargo test to generate Cargo.lock as the accepted Stage16 workflow does, archive generated lockfile on success, keep --locked for strict RED test in same job. No test, oracle, production Rust, counter, or stage-order policy change. No manual dispatch. Exact successor CI required; historical RED and Stage17 closure NOT_CLAIMED.
