# Stage42 / DISCOVERY39 — index0 reference-only contract

Status: INDEX0_CONTRACT_PREPARED; REF41_PIN_VERIFIED; REFERENCE_NUMERICS_NOT_RUN; PRODUCTION_SUPERVISOR_REVIEW_NOT_RUN; NATIVE_NOT_RUN; NOT_ACCEPTED.

Project: PC-BRANCH-ADA-TELUGU
Baseline live branch: Ada+తెలుగు
Baseline HEAD before this documentation-only commit: c518d02eceff5f6adbf7047351db5d8f90957e51
Authority: docs/STAGE_42_DISCOVERY39_SOURCE_CONTRACT.md. This file narrows the next source-only action to index 0; it does not replace or expand the existing 25-pair plan.

## 1. Exact index0 input

Foundation day: -15055671
Ordered offsets on each axis: (-5794, -18, 0, 18, 5794)
Cartesian order: calculation-day outer loop, target-day inner loop, both in the listed order, with no symmetry collapse.

Index 0 is therefore exactly:
- calculation_day = -15061465
- target_day = -15061465

Arithmetic: -15055671 - 5794 = -15061465.
This is a novel pair in the Stage42 candidate matrix. It is not the historical center anchor and is not interchangeable with a nearby pair.

Only this one pair is in scope for this preparation. Do not execute the other 24 pairs, batch them, or infer their results from index 0.

## 2. Frozen independent reference

Use only the original Python reference file:
- repository: Sargon17-Green/Pastafarian-Calendar
- commit: 0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4
- path: tests/normative_reference.py
- Git blob SHA: d58298c6b7be58fc1d1e2d64a0d203b7c42e4d53
- exact UTF-8 byte length: 39749
- exact byte SHA256: 75d56765b45892940326f67bd85a2c7c9874c01e43b49ee3553c9f6192d94378

The blob SHA, byte length, and byte SHA256 were checked against the exact pinned commit in this preparation. The file is the complete REF-41 source; do not substitute a branch-local oracle, generated fixture, catalog, or later copy.

Invocation to be performed in the source-only reference step:
NormativeCalendar.calendar_date_ids(-15061465, -15061465)

The ordered five-field output schema is:
1. year_number
2. cutlet_name_index
3. day_in_cutlet
4. month_name_index
5. day_in_month

No expected numeric tuple is recorded in this document: the REF-41 call has not been executed in this session. Do not fill the fields from Ada output, a historical branch-local oracle, or inference. Generate the expected tuple from the pinned REF-41 bytes first, then hash and preserve the exact one-record manifest.

## 3. One-case reference-run contract

Input count: exactly 1.
Input pair: (-15061465, -15061465).
Expected record count: exactly 1.
Expected scalar count: exactly 5.
Worker count: 1.
Memory limit: 1 GiB (1073741824 bytes).
Swap limit: 0.
Runtime envelope for the supervised execution: 175 seconds, followed by a 5-second stop grace.
No retry after a timeout, crash, malformed output, or nonzero exit. Preserve the complete partial evidence and classify the result as NOT_ACCEPTED.

Capture at minimum:
- exact REF-41 source commit, blob SHA, byte length, and byte SHA256;
- exact signed input pair;
- stdout and stderr as separate byte streams;
- process exit code and wall time;
- peak memory and effective memory/swap limits;
- one-record output bytes and their SHA256;
- the parsed five integer fields in the prescribed order.

Reject missing, duplicate, reordered, unexpected, non-integer, or out-of-domain fields; any nonzero exit; unexpected stderr; timeout; or a source digest mismatch. Domain checks remain those in the authoritative Stage42 source contract: year 4900..5100, cutlet index 1..17, day-in-cutlet 1..5778, month index 1..47, day-in-month 1..123.

This is a reference-only preflight. It must not invoke Ada, link or run the Ada executable, dispatch GitHub Actions, or emit a Native PASS marker.

## 4. Retention requirements derived from the accepted Dummy manager test

The V2 dummy harness uses a dedicated systemd unit with:
- RemainAfterExit=yes
- MemoryMax=1073741824
- MemorySwapMax=0
- RuntimeMaxSec=175
- TimeoutStopSec=5
- KillMode=control-group
- SendSIGKILL=yes
- Delegate=no
- NoNewPrivileges=yes

The positive receipt must preserve the same 32-hex InvocationID between live and retained observations. The live observation must identify the exact loaded unit and its cgroup. After the worker exits, the retained receipt must show ActiveState=active, SubState=exited, Result=success, ExecMainCode=1, ExecMainStatus=0, and MainPID=0. A final empty ControlGroup is acceptable only after the live cgroup path has been observed and cleanup has been independently proven.

Before explicit systemctl stop:
- the unique journal nonce must occur exactly once;
- every recorded witness PID must be gone, checked with PID plus process start time;
- cgroup.events must report populated 0, or the observed cgroup directory must have been removed;
- the cleanup evidence must be saved before stop, so stop cannot conceal manager cleanup failure.

The negative controls must retain a same-InvocationID failure receipt with Result=timeout or Result=signal as appropriate, and must independently prove PID/cgroup cleanup before explicit stop. These are lifecycle and evidence-retention requirements, not permission to run an Ada workload.

The host verification for dummy run 20261201_003950 reports GuestExit, ExitFile, WrapperExit, RunnerPass, Positive, Deadline, and ManagerStop all true; it records ada_native=NOT RUN and ci=NOT RUN. This is accepted Dummy evidence only.

## 5. Production supervisor source status

The V2 archive PC-BRANCH-ADA-TELUGU_STAGE42_DUMMY_RETENTION_QA_V2_20261129.zip contains RUN.sh, dummy_worker.py, dummy_manager_test.py, README.txt, logs, and SHA256SUMS. It does not contain supervisor.sh. Its README explicitly disclaims that the existing production supervisor.sh draft has been corrected.

No exact production supervisor.sh file, source path, or source digest was available in the live Ada branch tree or the inspected V2 package. Therefore:
- no production supervisor source was edited or recreated;
- the dummy lifecycle checks above are a review checklist only;
- production conformance remains unverified until the exact existing supervisor.sh draft and its source digest are available;
- do not claim the production supervisor is fixed or accepted based on the Dummy 3/3 result.

## 6. Gate boundary

This document is a source-only preparation artifact. It does not open or accept Stage42, does not change DEVELOPMENT_STAGE.md, and does not modify Ada algorithms or workflows. Issue #29 remains open and its Native-dispatch halt remains in force. No Ada Native call, CI dispatch, soak, merge, main update, or release is authorized by this document.

NEXT: obtain the exact existing production supervisor.sh source and digest for a surgical retention review; independently execute the single REF-41 index0 reference call under the stated bounds; preserve the five-field expected record and its digest. Reassess any later Native request only under the existing Issue #29 and Stage42 gates.
