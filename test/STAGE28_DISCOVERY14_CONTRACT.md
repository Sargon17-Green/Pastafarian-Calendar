# Stage28 Discovery14 short-selector domain

## Historical assumption and observation

Stage27 accepted the directional short selector at b40e089909fd5c43997eac4a9c2d255cab517bed. Its record 59e75506d81e484093216e441f1a17130f3b299a is anchored at 8b03d6e7350af9590878c524dbb1280730fd5c59. The implementation prompt v3 (SHA256 f40822d8e1683cd6ea60c2d86fcee66db676b08a3c6216e6f319ac7c92c77fc2) defines the legacy restriction and the wide reference at lines 770–789 and 4049–4078. Stages 28 and 29 are separate.

The short path assumes a single ring of size M can cover at least one complete block of N choices. For N > M the quotient is zero, so the covered interval is empty. No short-ring answer lies at or below zero. On small rings the Native probe inspects a full lap and verifies its return to the initial position. The actual-width probe computes the exact quotient and stops safely. No timeout or historical runtime failure is asserted. The existing short selector remains unchanged.

## Contract

The input tuple is M, N, first, step. Use 2 ≤ M ≤ 2^127 − 1, 1 ≤ first ≤ M, a positive arbitrary-precision N and step −1 or +1. The fixture reader supports signed decimal counts up to 320 digits excluding the sign. The unchanged BigInt implementation computes the block count before any narrowing. The probe reports the four inputs followed by status, short covered limit and pick. There is one ASCII space between fields and one LF after each row. End with END 3212.

| Status | Meaning | Output |
|---|---|---|
| 0 | Short selection | Stage27 limit and selection |
| 1 | Invalid ring, count, start or direction | Two zeros |
| 2 | Valid request beyond the short domain | Two zeros |

Status 2 is a diagnostic of the missing wide path. It is a divergence from a well-defined choice, even when the mathematical reference would select a value no greater than M. The Fortran component contains no wide correction. Only the independent test oracle assembles a larger integer and advances on that same integer without collecting replacement digits.

## Verification

* Require all 2660 small cases for M from 2 to 8, every N from 1 through M² + 1, every first answer and both directions. Independently compare reverse Horner construction to literal unit stepping on the assembled number.
* Include 508 actual-width cases up to 320 decimal digits. Cover the boundaries M, M + 1, and the neighbors of powers M² through M⁸. Add 44 invalid inputs with invalidity taking precedence over a wide request.
* Expect 554 successful short calls and 2614 unsupported wide requests. Of the wide reference choices, 1793 exceed M and 489 require rejection steps. Check the complete stream, the reference digest and 29 corruption controls.
* Require the pinned Stage27 accepted-source skip, exact ancestor, paths and source inventory, checked GNU Fortran, independent oracle, zero exits, empty stderr and exact output hashes. Bound each command to 60 seconds and 512 MiB virtual memory. Verify every uploaded evidence file and the job and run identities before acceptance.

The result covers only the missing wide domain. The Patch14 implementation, whole recurrence and full Stage01 acceptance remain separate.
