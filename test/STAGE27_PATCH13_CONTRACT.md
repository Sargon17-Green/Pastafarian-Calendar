# Stage27 Patch13 directional rejection

## Scope and source

The accepted Stage26 observation used commit 1f4e78127e8faaea5d1264c7c9559a1f9a077ff1. Its acceptance record is blob dd433aaa56f185a8fa21235406698055a28739d9 at 9713125b040a0e99cd5d645b3130eb06a5d18001. The original implementation prompt v3 has SHA256 f40822d8e1683cd6ea60c2d86fcee66db676b08a3c6216e6f319ac7c92c77fc2. See lines 758–769, 979–983, 1034–1045, 1303–1344 and 4025–4048.

Stage26 demonstrated that directly applying the historical modulo selector to every first answer gives extra occurrences to the first M mod N buckets. Patch13 adds a wrapper around the unchanged selector. It consumes an already formed answer stream with first and step. Generating a stream from bowls and seals, wide selection, calendar recurrence and full Stage01 acceptance are outside this bounded regression.

## Input, state and result

The production entry point patched_small_pick uses M = 2^127 − 1. The same pure kernel accepts smaller test rings. Inputs require 1 ≤ first ≤ M, 1 ≤ N ≤ M and step in {−1, +1}. No caller state changes. The diagnostics return the covered limit, the accepted answer and the number of unit steps. Invalid inputs return status 1 with four zero fields before division or legacy selection. Valid results have status 0.

Let L = floor(M/N) × N. Answers 1 through L go directly to the historical selector. Above L, every position encountered before wrapping forward to 1 or moving backward to L lies in the rejected suffix. Those endpoints are the first valid answers. The distances are (M − first) + 1 and first − L respectively. These fit a signed 128-bit integer, even when first + offset would overflow. Only the accepted answer reaches the preserved legacy call. The rule specifies deterministic selection and makes no assumption of statistical uniformity.

## Evidence gate

Each input record gives M, N, first and step. Output echoes those four integers followed by status, L, accepted answer, offset and selection. Require one space between decimal integers, one LF per record and a final END 7124 line.

* Require the exact 5840 Stage26 input records as a prefix. They include 5740 exhaustive small-ring cases and 100 actual-width cases. Match 762 changed and 5078 preserved selections, including 914 starts above L.
* Add 1244 distinct boundary records around signed word sizes, near-half divisors and long suffixes. Expect 327 changed and 917 preserved selections, with 404 starts above L. Require distance 2^126 − 1 in each direction.
* Add 40 invalid inputs and require all zero result fields with status 1. The Fortran probe also walks every small ring literally and checks the final bucket by subtraction.
* The independent integer oracle searches for the first acceptable offset in [0,M mod N] by bisection. The suffix is shorter than N and the covered interval is at least N long. There is no second crossing in this search interval. Check the preceding step, the entire ordered byte stream and 22 independently corrupted streams.
* Require exact source and predecessor pins, path inventory, the single historical call after rejection, 128-bit checked GNU Fortran, zero exits and empty stderr, 60 seconds and 512 MiB virtual memory per command. Check fixture, Native and report SHA256 digests, manifest and uploaded ZIP integrity. Acceptance requires automatic push CI including predecessor and canonical checks. Local predictions alone cannot satisfy this gate.
