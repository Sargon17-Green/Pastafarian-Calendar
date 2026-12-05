# Stage5 runtime VBASupport patch — BASIC+ਪੰਜਾਬੀ (2026-12-05)

## Owner-approved implementation

The owner approved an indirect runtime patch rather than adding `Option VBASupport 1` directly to the original module.

The public API remains `CalendarSpaghetti.calendarDateSpaghetti`. Its wrapper calls `Stage5Runtime.Stage5RuntimeEnsureVBASupport`, which calls a second function that:

1. Reads the exact `CalendarSpaghettiCore` module from the active `Standard` Basic library.
2. Verifies the expected `calendarDateSpaghetti` function signature and exact 9302 error site.
3. Inserts `Option VBASupport 1` immediately before `Option Explicit` in that module source.
4. Replaces the module with `BasicLibraries.replaceByName`, stores the library container, and reads the module back.
5. Fails closed on an unexpected source, conflicting option, or failed persistence. The public wrapper returns the explicit sentinel `E_RUNTIME_VBASUPPORT_PATCH_FAILED` instead of invoking the unpatched implementation.

Only when the public entry point is invoked does this patch run. The implementation module is patched before its function is called; it is not patched while it is executing. The patch is idempotent: later calls store/verify the existing directive without inserting another one.

## Why the indirection is necessary

LibreOffice documents `Option VBASupport 1` as a module-level directive that must precede executable code. It enables the VBA `Err` object and `Err.Raise`. A runtime call to `CompatibilityMode(True)` is not a substitute for this directive; an isolated LibreOffice 25.2.3.2 probe still returned error 91 after that runtime-mode call.

Official references:
- https://help.libreoffice.org/latest/en-US/text/sbasic/shared/ErrVBA.html
- https://help.libreoffice.org/latest/en-US/text/sbasic/shared/Compiler_options.html
- https://api.libreoffice.org/docs/idl/ref/interfacecom_1_1sun_1_1star_1_1script_1_1XPersistentLibraryContainer.html

## Local isolated UNO test

A disposable user Basic library was used to verify the indirection pattern:
- First invocation patched the implementation module and returned `9302|E_STAGE_02_DISCOVERY_ONLY|PATCHED`.
- Second invocation returned the same result; the existing directive was not inserted again.
- Public wrapper functions still delegated correctly.
- The source patch persisted across a full LibreOffice process restart.

This was a reduced integration fixture, not the full 46-case Stage5 acceptance run. The repository runner also supports --runtime-patch-only: 35 independent oracle probes plus the two production error-path calls, deliberately excluding the previously known 240-second S5Gate cost probe. This targeted mode does not change or satisfy the full Stage5 acceptance gate.

## Acceptance boundary

This corrects the VBA `Err.Raise` compatibility mismatch only. It does not implement the five-field production calendar, does not isolate the 240-second gate cost, and does not accept Stage5. Stage5 remains NOT_ACCEPTED until all 46 required native checks and the existing evidence gates pass. Stage2–Stage4 accepted evidence and the Stage3 source lock remain unchanged.
