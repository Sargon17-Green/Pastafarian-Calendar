<?php
declare(strict_types=1);

use Pastafari\Stage01\Patches\CanonicalJdnBoundary56;
use Pastafari\Stage01\Patches\Stage56YearStructureValidator56 as Pengesah;

// Pengesah QA berasingan. Pemanggil mesti mengesahkan asal saksi secara bebas.
final class SampulPintuQa56
{
    private const MEDAN = ['number','openGateIndex','closeGateIndex','openGateDay','closeGateDay'];

    private static function wajib(bool $ok, string $kod): void
    {
        if (!$ok) throw new InvalidArgumentException($kod);
    }

    public static function sahkan(int $c, array $tahun, array $pintu, array $saksi): array
    {
        self::wajib(($saksi['calculation_jdn'] ?? null) === $c, 'KONTEKS');
        self::wajib(($saksi['source_commit'] ?? null) === CanonicalJdnBoundary56::SOURCE_COMMIT, 'SUMBER');
        self::wajib(array_keys($tahun) === [4999,5000,5001] &&
            array_keys($saksi['years'] ?? []) === [4999,5000,5001], 'BIL_TAHUN');
        foreach ($tahun as $n => $y) {
            $r = $saksi['years'][$n];
            Pengesah::validateYearRecord($y);
            Pengesah::validateYearRecord($r);
            self::wajib($y['number'] === $n, 'NOMBOR');
            foreach (self::MEDAN as $k) self::wajib($y[$k] === $r[$k], 'IDENTITI');
            if ($n !== 4999) {
                $lalu = $tahun[$n-1];
                self::wajib($lalu['closeGateIndex'] === $y['openGateIndex'] &&
                    $lalu['closeGateDay'] === $y['openGateDay'], 'JAHITAN');
            }
        }
        self::wajib($tahun[5000]['openGateDay'] < $c && $c <= $tahun[5000]['closeGateDay'], 'SAUH');
        // Setiap tahun telah disahkan mempunyai 6 hingga 137 jurang sebelum range().
        $mula = $tahun[4999]['openGateIndex'];
        $akhir = $tahun[5001]['closeGateIndex'];
        $had = $akhir - $mula + 1;
        self::wajib(is_int($had) && $had >= 19 && $had <= 412, 'HAD');
        $rujukan = $saksi['gate_positions'];
        self::wajib(count($pintu) === $had && count($rujukan) === $had, 'BIL_PINTU');
        ksort($pintu, SORT_NUMERIC);
        ksort($rujukan, SORT_NUMERIC);
        $indeks = range($mula, $akhir);
        self::wajib(array_keys($pintu) === $indeks && array_keys($rujukan) === $indeks, 'INDEKS');
        foreach ($pintu as $i => $hari) {
            self::wajib(is_int($hari) && $hari === $rujukan[$i], 'HARI');
        }
        foreach ($tahun as $y) Pengesah::validateGatePositions($y, $pintu);
        return $pintu;
    }
}
