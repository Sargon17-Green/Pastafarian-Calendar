<?php
declare(strict_types=1);

use Pastafari\Stage01\BootstrapKernel;
use Pastafari\Stage01\SourceLanguageCatalog;
use Pastafari\Stage01\Patches\DateTuplePatch23;
use Pastafari\Stage01\Patches\YearStructureProvider56;
use Pastafari\Stage01\Patches\MonthWeavingRanker56;
use Pastafari\Stage01\Patches\Stage56YearStructureValidator56;

const PROJEK = 'PC-BRANCH-PHP-MALAY';
const SUMBER = 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786';
const CAP_PHP = '6049794adbc4785a0c5b5495ed04048f9d6262fe9c3c1f8e761d8ef9835971f8';
const SELEPAS = 'selepas';
define('OFSET_QA', ($argv[5] ?? '') === SELEPAS ? 1 : 0);
define('HARI', -13333901 + OFSET_QA);

function sah(bool $ok, string $kod): void {
    if (!$ok) throw new RuntimeException($kod);
}

function kaji(array $args): array {
    sah(count($args) === 5 + OFSET_QA && in_array($args[4], ['4999','5000','5001'], true), 'ARGUMEN');
    sah(PHP_VERSION === '8.3.37' && PHP_INT_SIZE === 8 && ini_get('memory_limit') === '512M', 'RUNTIME');
    $lokasi = realpath($args[1]);
    sah(is_string($lokasi), 'LOKASI');
    require_once $lokasi.'/tests/bootstrap.php';
    foreach (['YearStructureSlices56','MonthWeavingFrontier56','MonthWeavingAdjoint56',
        'MonthWeavingRanker56','UnboundedUniformChoice56','ContextualYear5000Anchor56',
        'YearStructureProvider56','CanonicalJdnBoundary56'] as $kelas) {
        require_once $lokasi.'/src/Patches/'.$kelas.'.php';
    }
    $mentah = file_get_contents($args[2]);
    sah(is_string($mentah) && hash('sha256', $mentah) === CAP_PHP, 'CAP_CALON');
    $data = json_decode($mentah, true, 512, JSON_THROW_ON_ERROR);
    $kes = $data['contexts'][4 + OFSET_QA];
    $peta = $data['gate_positions'];
    sah($data['project_id'] === PROJEK && $data['stage56_accepted'] === false &&
        $kes['gate_index'] === 1 && $kes['offset'] === OFSET_QA && $kes['calculation_jdn'] === HARI &&
        $peta[1] + OFSET_QA === HARI, 'KONTEKS_CALON');
    $tahun = array_column($kes['selection'], 'year');
    $saksi = json_decode(file_get_contents($args[3]), true, 512, JSON_THROW_ON_ERROR);
    sah($saksi['source_commit'] === SUMBER && $saksi['calculation_jdn'] === HARI &&
        array_column($saksi['years'], 'number') === [4999,5000,5001], 'KONTEKS_SAKSI');
    $rujukan = $saksi['years'];
    if (OFSET_QA === 1) {
        require_once __DIR__.'/../../src/Patches/Stage56YearStructureValidator56.php';
        require_once __DIR__.'/SampulPintuQa56.php';
        sah(is_callable([Stage56YearStructureValidator56::class, 'validate']), 'PENGESAH_TIADA');
        $batas = array_column($tahun, null, 'number');
        $lo = $batas[4999]['openGateIndex'];
        $hi = $batas[5001]['closeGateIndex'];
        sah($lo === -14 && $hi === 12, 'JULAT_SELEPAS');
        $peta = array_filter($peta, static fn(int $k): bool => $k >= $lo && $k <= $hi, ARRAY_FILTER_USE_KEY);
        $saksiJulat = $saksi;
        $saksiJulat['years'] = array_column($rujukan, null, 'number');
        $peta = SampulPintuQa56::sahkan(HARI, $batas, $peta, $saksiJulat);
    } else {
        sah(count($saksi['gate_positions']) === 22, 'BIL_PINTU');
        for ($i = -11; $i <= 10; ++$i) {
            sah($saksi['gate_positions'][$i] === $peta[$i], 'PINTU_TIDAK_SEPADAN');
        }
    }
    $n = (int)$args[4];
    $y = $tahun[$n - 4999];
    sah($y['number'] === $n, 'NOMBOR_TAHUN');
    $sampul = static fn(array $r): array => ['calculation_jdn'=>HARI,'source_commit'=>SUMBER,'year'=>$r];
    $sauh = static function (int $c) use ($rujukan, $sampul): array {
        sah($c === HARI, 'KONTEKS_SAUH');
        return $sampul($rujukan[1]);
    };
    $sahTahun = static function (int $c, int $no) use ($rujukan, $n, $sampul): array {
        sah($c === HARI && $no === $n, 'KONTEKS_TAHUN');
        return $sampul($rujukan[$no - 4999]);
    };
    $pintu = static function (int $i) use ($peta, $saksi): int {
        sah(isset($saksi['gate_positions'][$i]) && $saksi['gate_positions'][$i] === $peta[$i], 'PINTU_TIADA');
        return $peta[$i];
    };
    $kernel = new BootstrapKernel();
    $penyedia = new YearStructureProvider56($kernel, SUMBER);
    $struktur = $penyedia->buildVerified(HARI, $sampul($tahun[1]), $sauh, $y, $sahTahun, $pintu);
    if (OFSET_QA === 1) {
        Stage56YearStructureValidator56::validate($y, $struktur, $peta);
    }
    unset($penyedia);
    $ranker = new MonthWeavingRanker56();
    $panjang = $struktur['monthLengths'];
    $tenunan = $struktur['monthWeaving'];
    $jumlah = $ranker->count($panjang);
    $pangkat = $ranker->rank($panjang, $tenunan);
    sah($pangkat->sign() > 0 && $pangkat->compare($jumlah) <= 0 &&
        $ranker->unrank($panjang, $pangkat) === $tenunan, 'PANGKAT_TENUNAN');
    unset($ranker);

    $namaK = SourceLanguageCatalog::cutlets();
    $namaB = SourceLanguageCatalog::months();
    sah(SourceLanguageCatalog::LANGUAGE === 'ms' && array_keys($namaK) === range(1,17) &&
        array_keys($namaB) === range(1,47) && count(array_unique($namaK)) === 17 &&
        count(array_unique($namaB)) === 47, 'KATALOG');
    $patch = new DateTuplePatch23();
    $baca = static function (array $pilihan) use ($y, $struktur): array {
        sah($pilihan === $y, 'TAHUN_LALUAN');
        return $struktur;
    };
    $tuple = [];
    for ($h = $y['openGateDay'] + 1; $h <= $y['closeGateDay']; ++$h) {
        $t = $patch->calendarDate($kernel, HARI, $h, $tahun[1],
            static fn(array $r): array => $tahun[$r['number'] - 4999 + 1],
            static fn(array $r): array => $tahun[$r['number'] - 4999 - 1],
            $pintu, static fn(): array => $rujukan[1],
            static fn(array $r): array => $rujukan[$r['number'] - 4999 + 1],
            static fn(array $r): array => $rujukan[$r['number'] - 4999 - 1],
            $baca, 1);
        $k = array_search($t[1], $namaK, true);
        $b = array_search($t[3], $namaB, true);
        sah(is_int($k) && is_int($b) && $t === [$n, $namaK[$k], $t[2], $namaB[$b], $t[4]], 'NAMA_TUPLE');
        $tuple[] = [$n, $k, $t[2], $b, $t[4]];
    }
    return ['project_id'=>PROJEK,'stage56_accepted'=>false,'calculation_jdn'=>HARI,
        'candidate_sha256'=>CAP_PHP,'year'=>$y,'structure'=>$struktur,'tuples'=>$tuple,
        'rank_roundtrip'=>true,'rank'=>$pangkat->toString(),'count'=>$jumlah->toString(),
        'peak_bytes'=>memory_get_peak_usage(true)];
}

try {
    echo json_encode(kaji($argv), JSON_THROW_ON_ERROR), PHP_EOL;
} catch (Throwable $e) {
    fwrite(STDERR, $e->getMessage().' @ '.basename($e->getFile()).':'.$e->getLine().PHP_EOL);
    exit(2);
}
