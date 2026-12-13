# Stage29 Patch14 wide selection

## Scope and history

Stage28 observed 2614 valid requests with no short answer at
7747677c1e174b63673bf2557dc1cb9e5e50a6d7. Its acceptance record is blob
053b87504e0bf262c5e277023c86084a13d9819e at
5a2bdb1da3a8bd4ed5bbc21e555e1b6973d4fb17.
The implementation prompt v3 (SHA256
f40822d8e1683cd6ea60c2d86fcee66db676b08a3c6216e6f319ac7c92c77fc2)
defines the dispatcher, historical layers and exact rejection shortcut at
lines 770-789, 983-984, 1033-1045, 1303-1344 and 4025-4078.

The legacy short selector needs at least one complete block. Preserve the
Stage26 selector, Stage27 wrapper and Stage28 observation unchanged. Dispatch
before narrowing N. Retain the existing short path completely. The new
detour constructs exactly one word for a wide call and applies the same
one-based modulo rule to its first covered coordinate via a BigInt adapter.
A stream is supplied as first and step. Bowl generation, calendar recurrence
and full Stage01 acceptance are outside this bounded selector gate.

## Contract

The public entry point patched_pick takes first, step and a positive BigInt
count N. Its ring size M is 2^127 - 1. The same kernel pick_on_ring also
accepts smaller test rings with 2 <= M, 1 <= first <= M and step in {-1,+1}.
The fixture interface accepts signed decimal counts up to 320 magnitude
digits. It does not truncate a valid count to fit an integer kind.

* For N <= M, use the unchanged directional selector. Width is 1 and the
  initial coordinate is first.
* For N > M choose the least positive p with S = M^p >= N. Let digit j be
  (first - 1 + j * step) modulo M. Assemble Y = 1 + sum(digit j * M^j)
  for j from 0 through p - 1. Digit zero has the least weight.
* Set L = floor(S/N) * N. The first accepted coordinate A is the earliest
  value at most L on the same one-based ring of size S. Return the exact
  number of rejected positions and 1 + ((A - 1) modulo N).
* Invalid inputs take precedence over dispatch. Status 1 requires all seven
  numerical result fields to be zero. A valid selection has status 0.
  No input or shared state is mutated.

When Y exceeds L, the rejected suffix is contiguous. A forward walk visits
Y through S before wrapping to 1, so the exact distance is S - Y + 1.
A backward walk visits Y through L + 1 before reaching L, giving Y - L.
Every earlier position is rejected. When Y <= L the distance is zero.
No new digit is drawn during rejection. Integer operations on space, word,
limit, offset, accepted coordinate and rank use arbitrary precision on the
wide path. Signed ring arithmetic increments only a zero-based digit less
than M and handles the negative wrap before decrement.

## Evidence required

Input rows contain M, N, first and step. Echo these fields followed by
status, width, space, initial coordinate, limit, offset, accepted coordinate
and rank. Require decimal integers separated by one space, LF after every
record and the final line END 5902.

* Freeze the Stage28 prefix by its exact fixture hash. Reconstruct the
  recorded observation and the entire reference digest independently.
  Preserve 554 short and 44 invalid outcomes. Supply the 2614 missing wide
  choices, including 1793 ranks above M and 489 rejected starts.
* Add 2690 unique rows with 140 short, 2514 wide and 36 invalid inputs.
  Include counts around powers, limb and machine boundaries, repeated
  digit wraps, both directions, a maximum width of 1064 and distances
  beyond signed 128-bit range in each direction.
* The oracle uses division of N - 1 for the width, reverse Horner evaluation
  and bisection over the remainder interval. It checks the previous rejected
  coordinate and literally walks every case with S <= 4096. Require 2952
  literal checks and 56 rejected corruptions. The Native probe also walks
  rings of size at most eight when the width is at most four.
* Require the acceptance successor regression first, then exact source,
  ancestry and path checks, all mandatory push jobs, checked GNU Fortran,
  independent stream verification and the three pinned output digests.
  Each of the four commands has a 60-second limit and 512 MiB virtual
  memory cap. Require zero exits, empty stderr and verified ZIP, job and
  manifest evidence before accepting Stage29.
