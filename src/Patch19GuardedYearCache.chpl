module Patch19GuardedYearCache {
  use BigInteger;
  use Map;
  use Discovery19YearNumberCache only YearCachePayload;

  record GateFingerprint {
    var gateIndex: int;
    var gateDay: bigint;
  }

  record GuardedYearCacheEntry {
    // Точний bigint дня дії, без скороченого хешу чи втрати розрядів.
    var calculationDayFingerprint: bigint;
    var openGate: GateFingerprint;
    var closeGate: GateFingerprint;
    var value: YearCachePayload;
  }

  record GuardedYearCacheReceipt {
    var value: YearCachePayload;
    var hit: bool;
    var dayMismatch: bool;
    var openMismatch: bool;
    var closeMismatch: bool;
  }

  proc makeGuardedEntry(const ref requested: YearCachePayload): GuardedYearCacheEntry {
    return new GuardedYearCacheEntry(requested.calculationDay,
      new GateFingerprint(requested.year.openGateIndex, requested.year.openGateDay),
      new GateFingerprint(requested.year.closeGateIndex, requested.year.closeGateDay),
      requested);
  }

  proc sameGate(const ref a: GateFingerprint, const ref b: GateFingerprint): bool {
    return a.gateIndex == b.gateIndex && a.gateDay == b.gateDay;
  }

  // Старий LegacyYearNumberCache фізично збережено в DISCOVERY19.
  // Ключ нового маршруту так само містить тільки номер року.
  record GuardedYearNumberCache {
    var entries: map(string, GuardedYearCacheEntry);

    proc ref lookupPatched(const ref requested: YearCachePayload): GuardedYearCacheReceipt {
      const key = requested.year.number:string;
      const wanted = makeGuardedEntry(requested);
      var dayMismatch = false;
      var openMismatch = false;
      var closeMismatch = false;
      if entries.contains(key) {
        const prior = try! entries[key];
        dayMismatch = prior.calculationDayFingerprint != wanted.calculationDayFingerprint;
        openMismatch = !sameGate(prior.openGate, wanted.openGate);
        closeMismatch = !sameGate(prior.closeGate, wanted.closeGate);
        if !dayMismatch && !openMismatch && !closeMismatch then
          return new GuardedYearCacheReceipt(prior.value, true, false, false, false);
      }
      // Промах або відхилене влучення замінює значення того самого ключа.
      entries.addOrReplace(key, wanted);
      return new GuardedYearCacheReceipt(requested, false,
                                         dayMismatch, openMismatch, closeMismatch);
    }
  }
}
