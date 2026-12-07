# Stage36 / DISCOVERY18 — bounded acceptance

**Status: ACCEPTED_BOUNDED_DISCOVERY18.** This stage established that the target-year path must walk one year at a time from Year5000; the 365-day estimate is telemetry only.

## Exact Native evidence

- Tested SHA `eac7739569a2e49c1c54eb1dc001bffa79874e27`; tree `2b5bb9184971ab7b96ee1188ccb1c973bbc0279a`; parent `acb782eb26806d81a9b018b04e88e0babf04f84f`.
- Stage36 run/job `47881547611/146847320202`: completed SUCCESS; FPC 3.2.2; compile succeeded, runtime completed without stderr.
- Artifact `16087956361`, 2,536 bytes, SHA256 `6b1062760981c26bfedb6c90c9862ad988beac7d8fe3ff15594496ea313880c6`; independent download digest matches, ZIP CRC PASS, 7/7 manifest entries verified.
- 12/12 target vectors passed against the independent `TNormativeCalendar.LocateYear` and exact gate cache. The stepwise path made 121 forward and 125 backward one-year transitions; maximum per-target distance was 28 years. All 12 telemetry estimates differed from the authoritative year by 151–323 years (signed error range -301 to +323).
- Stage01, Stage02, Stage03, Stage27 and Names Lock all completed SUCCESS on the same SHA. Stage01 artifact `16088415748` SHA256 `a63df473b96361ced5123f268aa1d9db5167fceefe4335f40dd932a472273fb3`; Stage02 `16087102137` SHA256 `2e5e4d1ba1f6c4fe6306c2fd8de8db1a68697bed9d0a32117a89060c397c55dd`; Stage03 `16087323917` SHA256 `33687675cb730c1a0c1fa5f5772a3ac9231c782d29b6d0ab51f471609154d6ed`; Stage27 `16087738550` SHA256 `9fa83de9890a9abcaa531e721cd05d050db93912592c6a52a2874a426db4a408`. All four ZIP CRC checks passed; available internal manifests were verified. Names Lock run/job `47881547458/146847319061` SUCCESS.

## Initial harness failure and correction

Run `47880591319` compiled but exited 217 because the first probe called full `CalendarDate`, which materialized unrelated month/cutlet structure and hit an FNV64 overflow in `NormativeFamilies.HashKey` under `-Co`. No year-selection result was produced. The test-only `LocateYear` wrapper exposes the existing private `FindTargetYear` return value without changing its algorithm or the production source; the corrected Native run passed. No production arithmetic was changed to mask the unrelated hash overflow.

## Adjudication

Stage36 is **ACCEPTED_BOUNDED_DISCOVERY18**. The 365-day estimate is shown to be unsuitable as an authoritative year locator for all 12 tested targets. The production implementation must therefore walk from Year5000 through adjacent years only. No main/merge/release.
