# Canonical Stage10 DISCOVERY05 — reversed hidden storage

Parent: a44f27dfd24d92ae9b81af17e4252f741dc4bd27 (Stage09/PATCH04 accepted). Branch: SQL+தமிழ்.

Canonical source: 06-implementation-prompt.md (2026-08-26), especially lines 685–691 (PATCH05's exact correction), 959–966 (stage sequence), and 1015–1031 (DISCOVERY procedure). Stage10 is only DISCOVERY05.

The intentionally wrong storage order is [hidden7, hidden6, ..., hidden1]. The legacy lookup still treats array index k as hidden k, so it returns hidden 8-k. This stage deliberately does not apply the PATCH05 correction 8-k at lookup time and does not reverse the stored array back.

The candidate overlay adds a separate handler/lookup/prior-value/visible-drop route. The regression harness first executes the accepted Stage01–09 overlay sequence. It then loads this branch's locked SQL production dependencies (sql/03 through sql/06), restores the exact Stage03/PATCH01 save_value adapter, and snapshots the complete prior production namespace before the Stage10 overlay. No previous function is changed by the Stage10 overlay.

The current production visible-drop route is retained as a normative control. The independent oracle runs in a separate database and separate pastafari_sql_tamil_test namespace; it derives both the reversed legacy route and the correct normative route without calling candidate functions.

Frozen input corpus: four day-pairs (foundation/equal, before-to-after, after-to-before, and one full SAVE-modulus gap); seven hidden slots per pair; 46 visible drops per pair. The oracle exports exact per-slot and per-drop values into the run evidence directory. The candidate must match the independent legacy oracle for 28 hidden slots and 184 visible drops, while the unchanged production route matches normative output and the new reversed-storage route demonstrates EXPECTED_RED.

Acceptance gates: all prior Stage01–09 regressions; restored PATCH01 SAVE control 3/3; independent reference 184/184 plus hidden 28/28; candidate reversed-store match 28/28; production hidden-drop control 28/28; legacy route match 184/184; current production route normative control 184/184; observed divergence; previous definitions unchanged; exactly six new SQL IMMUTABLE STRICT functions; route/scope/no-future-patch checks; repeatability; production isolation 4/4.

No PATCH05 code, no Stage11 implementation, no main, merge, reset, release, or unrelated production-source edit.
