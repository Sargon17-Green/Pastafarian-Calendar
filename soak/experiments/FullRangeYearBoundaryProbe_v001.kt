package pastafari

import java.nio.charset.StandardCharsets
import java.nio.file.Files
import java.nio.file.Paths
import java.nio.file.StandardOpenOption

/**
 * Future boundary-only adapter for the frozen Kotlin production navigator.
 * This file is not executed during readiness work and never calls F(c,t).
 */
object FullRangeYearBoundaryProbeV001 {
    private const val C = "-15055671"
    private const val SOURCE_COMMIT = "0c703446d8a3b7435698bd16402ac5fa30e461c9"
    private const val SOURCE_PATH = "src/main/kotlin/pastafari/ProductionYearNavigator.kt"
    private const val SOURCE_BLOB_SHA1 = "60a883d078e6ab2d3bdd8cf8958d91bb7025a9de"

    private fun quote(value: String) = "\"$value\""

    private fun header() =
        "{" +
            "\"record_type\":\"header\"," +
            "\"schema\":\"PASTAFARI_FULL_RANGE_BOUNDARY_STREAM_V001/1\"," +
            "\"source_id\":\"KOTLIN_PROD_CY\"," +
            "\"source_commit\":\"$SOURCE_COMMIT\"," +
            "\"source_path\":\"$SOURCE_PATH\"," +
            "\"source_sha256\":null," +
            "\"source_blob_sha1\":\"$SOURCE_BLOB_SHA1\"," +
            "\"calculation_day\":\"$C\"," +
            "\"first_year\":0,\"last_year\":9999,\"year_count\":10000" +
            "}"

    private fun row(navigator: ProductionYearNavigator, year: ProductionYearInterval): String {
        val gates = ArrayList<String>()
        var index = year.openGateIndex
        while (index <= year.closeGateIndex) {
            gates.add(navigator.gateDay(index).toString())
            index += 1L
        }
        check(gates.size >= 7) { "E_KT_V001_MIN_GATE_GAPS" }
        check(gates.first() == year.openDay.toString() &&
            gates.last() == year.closeDay.toString()) { "E_KT_V001_GATE_ENDPOINT" }
        val gaps = gates.zipWithNext { a, b -> b.toLong() - a.toLong() }
        check(gaps.all { it in 42L..963L }) { "E_KT_V001_GATE_GAP_RANGE" }
        val length = year.closeDay - year.openDay
        check(length in ExactInt.of(252L)..ExactInt.of(5778L)) { "E_KT_V001_YEAR_LENGTH" }

        val gateJson = gates.joinToString(",", prefix = "[", postfix = "]") { quote(it) }
        return "{" +
            "\"record_type\":\"year\"," +
            "\"calculation_day\":\"$C\"," +
            "\"year\":" + quote(year.number.toString()) + "," +
            "\"open_gate_index\":" + quote(year.openGateIndex.toString()) + "," +
            "\"close_gate_index\":" + quote(year.closeGateIndex.toString()) + "," +
            "\"open_gate_day\":" + quote(year.openDay.toString()) + "," +
            "\"close_gate_day\":" + quote(year.closeDay.toString()) + "," +
            "\"first_target_day\":" + quote((year.openDay + 1L).toString()) + "," +
            "\"last_target_day\":" + quote(year.closeDay.toString()) + "," +
            "\"length_days\":" + quote(length.toString()) + "," +
            "\"gate_days\":" + gateJson +
            "}"
    }

    @JvmStatic
    fun main(args: Array<String>) {
        require(args.size == 1) { "E_KT_V001_EXPECT_OUTPUT_PATH" }
        val output = Paths.get(args[0]).toAbsolutePath()
        require(!Files.exists(output)) { "E_KT_V001_NO_OVERWRITE" }

        val c = ExactInt.of(-15055671L)
        // Original defaults are 8,192 indexes and 128 transitions. Request the
        // original implementation's existing 100,000-index hard ceiling.
        val navigator = ProductionYearNavigator(
            maxGateAbsIndex = 100000,
            maxYearTransitions = 10000
        )
        val years = arrayOfNulls<ProductionYearInterval>(10000)
        val center = navigator.year5000(c)
        check(center.number.toString() == "5000") { "E_KT_V001_CENTER_YEAR" }
        years[5000] = center

        var current = center
        for (number in 5001..9999) {
            current = navigator.nextYear(c, current)
            check(current.number.toString() == number.toString()) { "E_KT_V001_FORWARD_SEQUENCE" }
            years[number] = current
        }
        current = center
        for (number in 4999 downTo 0) {
            current = navigator.previousYear(c, current)
            check(current.number.toString() == number.toString()) { "E_KT_V001_BACKWARD_SEQUENCE" }
            years[number] = current
        }

        Files.newBufferedWriter(
            output, StandardCharsets.UTF_8,
            StandardOpenOption.CREATE_NEW, StandardOpenOption.WRITE
        ).use { writer ->
            writer.append(header()).append('\n')
            for (number in 0..9999) {
                val year = years[number] ?: error("E_KT_V001_MISSING_YEAR_$number")
                writer.append(row(navigator, year)).append('\n')
            }
        }
        println("KOTLIN_ORIGINAL_FULL_RANGE_BOUNDARIES_WRITTEN_NOT_DATE_CONVERSIONS")
    }
}
