<?php
declare(strict_types=1);

use Pastafari\Stage01\BootstrapKernel;
use Pastafari\Stage01\SourceLanguageCatalog;
use Pastafari\Stage01\Patches\CanonicalJdnBoundary56;
use Pastafari\Stage01\Patches\DateTuplePatch23;
use Pastafari\Stage01\Patches\Stage56YearStructureValidator56 as Pengesah;

const CAP_INPUT = '9cdb92a1e0f9b2e65af7966d8376b7409469166137d06e43ca98a5f181d74575';
const MULA_QA = -13339657;
const AKHIR_QA = -13328341;
const HARI_QA = [-13333901, -13333900];

function wajibQa(bool $ok, string $kod): void {
    if (!$ok) throw new InvalidArgumentException($kod);
}

// Cache tempatan bagi satu kelompok. Objek kernel dan PATCH23 kekal sama bagi kedua-dua konteks.
final class LaluanBekuQa56 {
    private array $cap = [];
    public int $muat = 0;
    public int $gunaSemula = 0;

    public function __construct(
        private readonly BootstrapKernel $kernel,
        private readonly DateTuplePatch23 $patch,
        array $asal
    ) {
        foreach ($asal as $i => $x) {
            wajibQa($x['c'] === HARI_QA[$i], 'ASAL');
            foreach ($x['struktur'] as $n => $r) {
                $this->cap[$x['c']][$n] = hash('sha256', serialize($r['structure']));
            }
        }
    }

    public function kelompok(array $x, array $sasaran): array {
        wajibQa(array_is_list($sasaran) && count($sasaran) >= 1 && count($sasaran) <= 9, 'KELOMPOK');
        ['c'=>$c, 'tahun'=>$y, 'saksi'=>$s, 'struktur'=>$beku] = $x;
        $g = SampulPintuQa56::sahkan($c, $y, $x['pintu'], $s);
        foreach ($sasaran as $j) {
            wajibQa(is_int($j), 'JENIS');
            CanonicalJdnBoundary56::translatedPair($c, $j, $s['source_commit']);
            wajibQa($j > $y[4999]['openGateDay'] && $j <= $y[5001]['closeGateDay'], 'JULAT');
        }
        $w = $s['years'];
        $cache = [];
        $ambil = function (array $pilihan) use ($c, $y, $g, $beku, &$cache): array {
            $n = $pilihan['number'];
            wajibQa($pilihan === $y[$n], 'LALUAN');
            if (!isset($cache[$n])) {
                $r = $beku[$n];
                wajibQa($r['calculation_jdn'] === $c, 'KONTEKS_STRUKTUR');
                wajibQa($r['year'] === $pilihan, 'TAHUN_STRUKTUR');
                Pengesah::validate($pilihan, $r['structure'], $g);
                wajibQa(hash_equals($this->cap[$c][$n], hash('sha256', serialize($r['structure']))),
                    'CAP_STRUKTUR');
                $cache[$n] = $r['structure'];
            }
            return $cache[$n];
        };
        $potongan = SourceLanguageCatalog::cutlets();
        $bulan = SourceLanguageCatalog::months();
        $hasil = [];
        foreach ($sasaran as $j) {
            $t = $this->patch->calendarDate($this->kernel, $c, $j, $y[5000],
                static fn(array $a): array => $y[$a['number']+1],
                static fn(array $a): array => $y[$a['number']-1],
                static fn(int $i): int => $g[$i],
                static fn(): array => $w[5000],
                static fn(array $a): array => $w[$a['number']+1],
                static fn(array $a): array => $w[$a['number']-1],
                $ambil, 1);
            $k = array_search($t[1], $potongan, true);
            $b = array_search($t[3], $bulan, true);
            wajibQa(is_int($k) && is_int($b) && $t === [$t[0],$potongan[$k],$t[2],$bulan[$b],$t[4]], 'NAMA');
            $hasil[] = [$t[0],$k,$t[2],$b,$t[4]];
        }
        $muat = count($cache);
        $guna = count($hasil) - $muat;
        $this->muat += $muat;
        $this->gunaSemula += $guna;
        return [$c, $sasaran, $hasil, $muat, $guna];
    }
}

function kawalanQa(array $x, array $lain): Generator {
    $h = [$x['c']];
    $u = $x;
    $u['saksi'] = $lain['saksi'];
    yield ['saksi', 'KONTEKS', $u, $h];
    $u['saksi']['calculation_jdn'] = $x['c'];
    yield ['label', 'IDENTITI', $u, $h];
    $u = $x;
    $u['saksi']['source_commit'] = str_repeat('0', 40);
    yield ['sumber', 'SUMBER', $u, $h];
    $u = $x;
    ++$u['pintu'][1];
    yield ['pintu', 'HARI', $u, $h];
    yield ['kosong', 'KELOMPOK', $x, []];
    yield ['sepuluh', 'KELOMPOK', $x, array_fill(0, 10, $x['c'])];
    yield ['kunci', 'KELOMPOK', $x, [1=>$x['c']]];
    yield ['jenis', 'JENIS', $x, [$x['c'], (string)$x['c']]];
    yield ['sebelum', 'JULAT', $x, [$x['c'], $x['tahun'][4999]['openGateDay']]];
    yield ['selepas', 'JULAT', $x, [$x['c'], $x['tahun'][5001]['closeGateDay']+1]];
    foreach ([4999,5000,5001] as $n) {
        // Baca tahun lain dua kali sebelum kerosakan supaya cache sudah digunakan.
        $awal = $n === 5000 ? MULA_QA : $x['c'];
        $j = [$awal, $awal, $x['tahun'][$n]['closeGateDay']];
        $u = $x;
        $u['struktur'][$n] = $lain['struktur'][$n];
        yield ["sampul-$n", 'KONTEKS_STRUKTUR', $u, $j];
        $u['struktur'][$n]['calculation_jdn'] = $x['c'];
        yield ["tahun-$n", 'TAHUN_STRUKTUR', $u, $j];
        $u['struktur'][$n]['year'] = $x['tahun'][$n];
        $kod = $n === 5000 ? 'GATE_OR_NAME_MISMATCH' : 'PARTITION_TOTAL';
        yield ["mentah-$n", 'STAGE56_API_CUTLET_'.$kod, $u, $j];
        // Permutasi nama masih sah dari segi bentuk. Ikatan kepada arkib mesti menolaknya.
        $u = $x;
        $nama = $u['struktur'][$n]['structure']['monthNameIndices'];
        [$nama[0], $nama[1]] = [$nama[1], $nama[0]];
        $u['struktur'][$n]['structure']['monthNameIndices'] = $nama;
        yield ["nama-$n", 'CAP_STRUKTUR', $u, $j];
    }
}

function jalankanQa(): array {
    wajibQa(PHP_VERSION === '8.3.37' && PHP_INT_SIZE === 8 &&
        ini_get('memory_limit') === '512M' && !ini_get('opcache.enable_cli'), 'PHP');
    require_once 'php-production-source/tests/bootstrap.php';
    require_once 'php-production-source/src/Patches/CanonicalJdnBoundary56.php';
    require_once __DIR__.'/../../src/Patches/Stage56YearStructureValidator56.php';
    require_once __DIR__.'/SampulPintuQa56.php';
    wajibQa(SourceLanguageCatalog::LANGUAGE === 'ms', 'BAHASA');
    $mentah = file_get_contents('input-silang.json');
    wajibQa(is_string($mentah) && hash('sha256', $mentah) === CAP_INPUT, 'CAP_INPUT');
    $asal = json_decode($mentah, true, 64, JSON_THROW_ON_ERROR);
    $cap = hash('sha256', serialize($asal));
    $laluan = new LaluanBekuQa56(new BootstrapKernel(), new DateTuplePatch23(), $asal);
    $fail = fopen('bukti/jejak.jsonl', 'xb');
    $catat = static function (string $tag, array $r, ?string $sebab) use ($fail): void {
        $teks = json_encode([$tag, ...$r, $sebab], JSON_THROW_ON_ERROR)."\n";
        wajibQa(fwrite($fail, $teks) === strlen($teks), 'TULIS');
    };
    $bil = 0;
    foreach (['AB'=>[0,1], 'BA'=>[1,0]] as $tag => $urutan) {
        $tarikh = $tag === 'AB' ? range(MULA_QA, AKHIR_QA) : range(AKHIR_QA, MULA_QA);
        foreach (array_chunk($tarikh, 9) as $sasaran) {
            foreach ($urutan as $i) {
                $catat($tag, $laluan->kelompok($asal[$i], $sasaran), null);
                ++$bil;
            }
        }
    }
    $tolak = $pulih = 0;
    $uji = [MULA_QA, HARI_QA[0], AKHIR_QA, HARI_QA[1], MULA_QA, AKHIR_QA,
            -13336711, -13332251, HARI_QA[0]];
    foreach ([0,1] as $i) {
        foreach (kawalanQa($asal[$i], $asal[1-$i]) as [$nama,$kod,$ubah,$j]) {
            try {
                $laluan->kelompok($ubah, $j);
                throw new RuntimeException("TERLEPAS_$nama");
            } catch (InvalidArgumentException $e) {
                wajibQa($e->getMessage() === $kod, "$nama ".$e->getMessage());
                ++$tolak;
                foreach ([$i,1-$i] as $k) {
                    $catat($nama, $laluan->kelompok($asal[$k], $uji), $e->getMessage());
                    ++$pulih;
                }
            }
        }
    }
    wajibQa(fclose($fail) && $cap === hash('sha256', serialize($asal)), 'MUTASI');
    wajibQa($bil === 5032 && $tolak === 44 && $pulih === 88, 'LIPUTAN');
    return ['project_id'=>'PC-BRANCH-PHP-MALAY','stage56_accepted'=>false,'sha256'=>CAP_INPUT,
        'kelompok'=>$bil,'penolakan'=>$tolak,'pemulihan'=>$pulih,'muat'=>$laluan->muat,
        'guna_semula'=>$laluan->gunaSemula,'proses'=>1];
}

try {
    echo json_encode(jalankanQa(), JSON_THROW_ON_ERROR), PHP_EOL;
} catch (Throwable $e) {
    fwrite(STDERR, $e->getMessage().' @ '.basename($e->getFile()).':'.$e->getLine().PHP_EOL);
    exit(2);
}
