package pastafari;

/** Delayed single-JVM harness for observing the detached owner after crash.
 * It invokes only the archived-row catalog renderer; never the date bridge F(c,t).
 */
public final class DelayedNativeCatalogReplay {
    public static void main(String[] args) throws Exception {
        if (args.length != 0) throw new IllegalArgumentException("E_FIXTURE_ARGS");
        Thread.sleep(6000L);
        NativeCatalogDateRenderer.main(new String[] {"--replay-archived-rows"});
    }
}
