# v301 — Exact pinned pilot weaving dependency review (SOURCE_STATIC / SOURCE_MODEL)

Scope: REF-41 Python normative reference at 0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4 and PROD-KT-CY Kotlin production at 0c703446d8a3b7435698bd16402ac5fa30e461c9. Supplement v300; no change to original source, no native F, no admission, no annual credit, no hold release. Review is of the month-weaving component, not every mathematical phase.

## Reviewed evidence

- v300 exact QA fe1ac9493623f51749b9b47c88aa7de82c74b109, run 46307461107, artifact 15327599801, ZIP SHA256 db14ef3dcda9721c001ac08c34b3c24726cb7395c9a0416941b5130be7d2130b; downloaded CRC clean, six static tests OK. Distinct source closures; same 12 canonical mathematical fingerprints; independent origin unproven.
- Python tests/normative_reference.py blob d58298c6b7be58fc1d1e2d64a0d203b7c42e4d53, SHA256 75d56765b45892940326f67bd85a2c7c9874c01e43b49ee3553c9f6192d94378, class MonthWeavingFamily. Git path history four commits; earliest returned commit 124569d86bd585a40f8e6d9aa64a37ec60cc5ad8, author timestamp 2026-08-27T16:41:28Z. Retrieved class substring through the next top-level def brute_weavings is exactly equal to pinned class (4527 characters).
- Kotlin src/main/kotlin/pastafari/ProductionMonthWeavingEngine.kt blob d69edc09b94ae630586c619bf8d0592fa21. Git path history five commits; earliest returned 4f9e0c53aa7636eebb59ceb9ea23282ccb6fdded, author timestamp 2026-10-27T10:29:51Z: explicit stack and full remaining-vector memo, not the final suffix algorithm. 9ef7abd753b15522be087a16b3a21ed88cca66d5, author timestamp 2026-10-28T14:49:47Z: suffix DP and exact ratio implementation; fetched file exactly equal to pinned file (8900 characters).
- The dates are Git author metadata, not proof of actual invention dates, and path history does not establish that code was never moved, copied, or derived from shared guidance. No accusation or inference of copying.

## Mathematical identity of the counting recurrence

Let L_j be the length of unopened month j, and s the total remaining tokens of opened months. Let H_j(s) count completions relative to one fixed word of opened tokens obeying ordered last occurrences. Terminal H_m(s)=1. For L=L_j>=2, Python computes a weighted prefix sum in y from L-1 through s+L-1:

    H_j(s) = sum_{y=L-1}^{s+L-1} C(y-1,L-2) H_{j+1}(y)
           = sum_{r=0}^{s} C(r+L-2,L-2) H_{j+1}(r+L-1).

Subtract H_j(s-1), using H_j(-1)=0, to obtain exactly the Kotlin recurrence:

    H_j(s) = H_j(s-1) + C(s+L-2,L-2) H_{j+1}(s+L-1).

Kotlin initializes coefficient 1 at s=0 and updates coefficient by (s+L-1)/(s+1), which is the exact binomial ratio. Both singleton rows are constant H_{j+1}(0). The canonical full-date domain is month lengths 4..123 (Python MIN_MONTH_DAYS=4, MAX_MONTH_DAYS=123); no assertion of full-domain equivalence outside canonical lengths. The suffix-table factorization is mathematically the same, not two independent counting models.

## Different unranking implementation

For opened remaining lengths n_i>0 and prefix sums S_i=sum_{k=closed}^{i}n_k, Python computes the number of ordered-last words P=product_{i=closed+1}^{opened-1} C(S_i-1,n_i-1), and multiplies by H_opened(S_last) for each candidate successor. Kotlin instead keeps the parent's count and uses the exact factor P(child)/P(parent). For a legal opened choice i>closed this factor is (n_i-1)/(S_i-1) times product_{k=i+1}^{opened-1} S_{k-1}/(S_k-1) only if derived correctly: the latter denominator is S_k-1 and numerator is S_{k-1}, as directly in openedBranchRatios. For i=closed omit the first factor. This follows by taking binomial ratios after subtracting one from n_i and all subsequent prefix sums; if the first month closes, removing its zero remaining count leaves the same product. Kotlin further multiplies by H_opened(s-1)/H_opened(s). The unopened choice is obtained by subtracting the sum of all legal opened-choice blocks from the parent count. Python explicitly evaluates the new state; Kotlin uses the complement. Python builds the whole word, Kotlin stops at target offset. These are meaningful implementation differences, but a shared defect in the suffix factorization can affect both.

## Verdict and effect on admission

- Distinct source implementations: supported by v300, strengthened here by directly inspected path histories.
- Month-weaving counting-model independence: NOT established; proven algebraically equivalent suffix recurrence. Separate implementation / arithmetic can expose implementation errors, not a common mathematical-model error.
- Historical independent derivation of the full converter: UNPROVEN. No two-independent-engine certification from this pair alone.
- The old v299 renderer replay is COMPONENT_NATIVE, not original F. v038 receipts explicitly have trusted_execution_attested=false and official_soak_authorized=false; no new date comparison.
- Pilot candidate pair remains provisional for compatibility/transport validation only until reviewed admission. Do not drop either engine or replace source. A genuinely separate count/rank model (e.g. independently transcribed exhaustive ordered-first/last multiset oracle on bounded geometries, then separately justified scalable extension) is needed to test shared-model risk, not merely a translated recurrence.
- Coordinate terminology: original Kotlin bridge comment says JDN, but v300 proves signed engine-day parsed directly; authoritative relation JDN=engineDay+1721425. For pinned pilot c=-15055671, JDN=-13334246. Correct documentation only; never apply the offset a second time.
- Source separation, local Windows preflight, complete runtime dependency locks, independent boundary authority, and formal Issue #29 disposition remain distinct gates. No new converter dispatch. All official annual/independent-engine credits remain zero. Broad start/end/c policy remains undecided.
