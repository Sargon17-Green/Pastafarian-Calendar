import java.nio.ByteBuffer;
public class JvmEnvelopeProbe {
  public static void main(String[] args) {
    byte[] heap = new byte[384 * 1024 * 1024];
    for (int p=0; p<heap.length; p+=4096) heap[p]=(byte)(p>>>12);
    ByteBuffer direct = ByteBuffer.allocateDirect(96 * 1024 * 1024);
    for (int p=0; p<direct.capacity(); p+=4096) direct.put(p,(byte)(p>>>12));
    Runtime r=Runtime.getRuntime();
    System.out.printf("heap_max=%d;heap_used=%d;direct=%d;processors=%d%n",
      r.maxMemory(),r.totalMemory()-r.freeMemory(),direct.capacity(),r.availableProcessors());
    if (r.maxMemory()!=512L*1024*1024 || direct.capacity()!=96L*1024*1024 ||
        r.availableProcessors()!=2 || heap[0]!=0 || direct.get(0)!=0) System.exit(9);
  }
}
