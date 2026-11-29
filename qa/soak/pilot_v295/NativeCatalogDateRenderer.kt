package pastafari

/** QA-only native catalog rendering. The original seven numeric fields are
 * preserved verbatim. No date conversion or calendar engine call is made.
 * Future admitted transport must call the unchanged bridge in the same JVM.
 */
object NativeCatalogDateRenderer {
    private val signed = Regex("(?:0|-?[1-9][0-9]*)")
    private val positive = Regex("[1-9][0-9]*")
    fun render(fields: List<String>): List<String> {
        require(fields.size == 7 && fields.take(3).all { signed.matches(it) } &&
            fields.drop(3).all { positive.matches(it) }) { "E_DATE_FIELDS" }
        val cutlet = fields[3].toInt()
        val month = fields[5].toInt()
        require(cutlet in 1..17 && month in 1..47) { "E_CATALOG_INDEX" }
        val names = listOf(SourceLanguageCatalog.cutlet(cutlet), SourceLanguageCatalog.month(month))
        require(names.all { it.isNotEmpty() && it.none { c -> c == '\t' || c == '\r' || c == '\n' || c == '\u0000' } }) { "E_CATALOG_NAME" }
        return fields + names
    }
    private fun emit(line: String) {
        System.out.write((line + "\n").toByteArray(Charsets.UTF_8))
        System.out.flush()
    }
    @JvmStatic fun main(args: Array<String>) {
        when (args.toList()) {
            listOf("--catalog-proof") -> {
                emit("VERSION\t${SourceLanguageCatalog.VERSION}")
                for (i in 1..17) emit("C\t$i\t${SourceLanguageCatalog.cutlet(i)}")
                for (i in 1..47) emit("M\t$i\t${SourceLanguageCatalog.month(i)}")
            }
            listOf("--replay-archived-rows") -> {
                while (true) {
                    val row = readLine() ?: break
                    emit(render(row.split('\t')).joinToString("\t"))
                }
            }
            else -> error("E_NATIVE_DISPATCH_DISABLED")
        }
    }
}
