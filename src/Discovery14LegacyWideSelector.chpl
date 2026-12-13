module Discovery14LegacyWideSelector {
  use BigInteger;
  use ExactMath only M;
  use Patch12LatchedSuccessor;
  use Discovery13BiasedSelector;
  use Patch13UnbiasedSelector;

  record Discovery14Context {
    var prior: Patch12Context;
    var shortDispatches: int = 0;
    var wideDispatches: int = 0;
  }

  proc makeDiscovery14Context(const ref c: bigint, const ref t: bigint): Discovery14Context {
    var result: Discovery14Context;
    result.prior = makePatch12Context(c, t);
    return result;
  }

  proc discovery14Ask(const ref ctx: Discovery14Context, bowlId: int,
                      const ref seal: bigint): Discovery13Stream {
    return discovery13Ask(ctx.prior, bowlId, seal);
  }

  // У Discovery14 маршрут широкого вибору досі викликає процедуру короткого вибору.
  // Перевірку N<=M у Patch13 навмисно збережено. Повноцінний широкий вибір додає Patch14.
  proc legacyWideSelection(ref ctx: Discovery14Context,
                           const ref stream: Discovery13Stream,
                           const ref n: bigint): Patch13Selection {
    ctx.wideDispatches += 1;
    writeln("STAGE_28_WIDE_ROUTE=LEGACY_SHORT_REUSE");
    return patch13Pick(stream, n);
  }

  proc discovery14Pick(ref ctx: Discovery14Context,
                       const ref stream: Discovery13Stream,
                       const ref n: bigint): Patch13Selection {
    if n < 1 then halt("Некоректний розмір родини для вибору.");
    if n <= M {
      ctx.shortDispatches += 1;
      return patch13Pick(stream, n);
    }
    return legacyWideSelection(ctx, stream, n);
  }
}
