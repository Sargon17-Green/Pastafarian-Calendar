package pastafari;

import java.nio.charset.StandardCharsets;
import java.util.List;

/** One-day transport for the pinned original converter. Admission remains closed. */
public final class NamedDateTransport {
    private static void requireAdmission() {
        throw new SecurityException("E_ISSUE29_NATIVE_DISPATCH_DISABLED");
    }
    public static void main(String[] args) throws Exception {
        requireAdmission(); // before stdin, engine access or any output
        if (args.length != 0) throw new IllegalArgumentException("E_TRANSPORT_ARGS");
        byte[] raw = System.in.readNBytes(256);
        String text = new String(raw, StandardCharsets.US_ASCII);
        if (raw.length == 256 || !text.matches("(?:0|-?[1-9][0-9]*)\\t(?:0|-?[1-9][0-9]*)\\n"))
            throw new IllegalArgumentException("E_TRANSPORT_INPUT");
        String[] in = text.substring(0, text.length()-1).split("\\t", -1);
        List<String> numeric = Post55ProductionDateBridge.INSTANCE.convert(
            ExactInt.Companion.parse(in[0]), ExactInt.Companion.parse(in[1]));
        List<String> named = NativeCatalogDateRenderer.INSTANCE.render(numeric);
        if (named.size()!=9 || !named.subList(0,7).equals(numeric) ||
            !numeric.get(0).equals(in[0]) || !numeric.get(1).equals(in[1]))
            throw new IllegalStateException("E_TRANSPORT_OUTPUT");
        System.out.write((String.join("\t", named)+"\n").getBytes(StandardCharsets.UTF_8));
        System.out.flush();
    }
}
