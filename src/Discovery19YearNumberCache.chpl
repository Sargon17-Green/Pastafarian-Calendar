module Discovery19YearNumberCache {
  use BigInteger;
  use Map;
  use Patch18YearWalk only HistoricalYear;

  // Значення містить обчислений рік і день дії, з яким його отримано.
  // Поки ще немає повної історичної структури року; це її мінімальне
  // фактичне значення на прийнятому маршруті PATCH18.
  record YearCachePayload {
    var calculationDay: bigint;
    var year: HistoricalYear;
  }

  record LegacyYearCacheReceipt {
    var value: YearCachePayload;
    var hit: bool;
  }

  record LegacyYearNumberCache {
    var entries: map(string, YearCachePayload);

    proc ref legacyLookup(const ref requested: YearCachePayload): LegacyYearCacheReceipt {
      // Історична помилка: десятковий запис тільки номера року.
      // День дії і межі воріт не беруть участі в перевірці влучення.
      const key = requested.year.number:string;
      if entries.contains(key) {
        const prior = try! entries[key];
        return new LegacyYearCacheReceipt(prior, true);
      }
      entries.add(key, requested);
      return new LegacyYearCacheReceipt(requested, false);
    }
  }
}
