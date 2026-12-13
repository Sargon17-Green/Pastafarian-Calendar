<?php
declare(strict_types=1);

namespace Pastafari\Stage01\Patches;

use Pastafari\Stage01\BootstrapKernel;
use RuntimeException;

$akar = dirname(__DIR__, 2);
require_once $akar . '/tests/bootstrap.php';
foreach (['CanonicalJdnBoundary56', 'ContextualYear5000Anchor56',
          'Stage56YearStructureValidator56', 'Stage56OptInDateTupleApi56'] as $kelas) {
    require_once $akar . '/src/Patches/' . $kelas . '.php';
}

function mesti(bool $ok, string $mesej): void
{
    if (!$ok) {
        throw new RuntimeException($mesej);
    }
}

// Pengganti khusus proses ini. Pemeriksaan struktur dan cache kekal di dalam API.
final class YearStructureProvider56
{
    public static array $data = [];
    public static array $panggilan = [];
    public static ?array $suntikan = null;
    public static BootstrapKernel $bersama;

    public function __construct(BootstrapKernel $kernel, private readonly string $sumber)
    {
        mesti($kernel === self::$bersama && $sumber === CanonicalJdnBoundary56::SOURCE_COMMIT, 'Kernel atau sumber');
    }

    public function buildVerified(int $hari, array $calon, callable $sauh, array $tahun,
                                  callable $saksi, callable $pintu): array
    {
        $n = $tahun['number'];
        self::$panggilan[] = [$hari, $n];
        $r = self::$data[$hari];
        $asas = (new ContextualYear5000Anchor56())->bind($hari, $calon, $sauh);
        $salinan = $r[$n]['tahun'];
        ksort($salinan);
        ksort($tahun);
        mesti($asas === $r[5000]['tahun'] && $tahun === $salinan, 'Tahun atau sauh');
        $bukti = $saksi($hari, $n);
        mesti($bukti['calculation_jdn'] === $hari && $bukti['source_commit'] === $this->sumber
              && $bukti['year'] === $r[$n]['tahun'], 'Saksi');
        foreach (['open', 'close'] as $sisi) {
            mesti($pintu($tahun[$sisi . 'GateIndex']) === $tahun[$sisi . 'GateDay'], 'Pintu');
        }
        $s = $r[$n]['struktur'];
        if (self::$suntikan !== null && self::$suntikan[0] === $hari && self::$suntikan[1] === $n) {
            if (self::$suntikan[2] === 'silang') {
                return self::$data[self::$suntikan[3]][$n]['struktur'];
            }
            $s['monthWeaving'][0] = 0;
        }
        return $s;
    }
}

function kelompok(string $tag, Stage56OptInDateTupleApi56 $api, int $hari, array $tarikh,
                  ?string $kod = null): void
{
    YearStructureProvider56::$panggilan = [];
    try {
        $hasil = $api->calendarDates($tarikh);
        mesti($kod === null && count($hasil) === count($tarikh), 'Kawalan atau saiz');
        $nilai = hash('sha256', json_encode($hasil, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
    } catch (\InvalidArgumentException $e) {
        if ($kod === null || $e->getMessage() !== $kod) {
            throw $e;
        }
        $nilai = $kod;
    }
    $panggilan = YearStructureProvider56::$panggilan;
    mesti(array_unique(array_column($panggilan, 0)) === [$hari], 'Konteks silang');
    echo json_encode([$tag, $hari, $tarikh, array_column($panggilan, 1), $nilai], JSON_THROW_ON_ERROR), "\n";
}

mesti(PHP_VERSION === '8.3.37' && PHP_INT_SIZE === 8 && ini_get('memory_limit') === '512M'
      && !extension_loaded('gmp'), 'Konfigurasi PHP');
mesti((new \ReflectionClass(YearStructureProvider56::class))->getFileName() === __FILE__, 'Asal pembekal');
$mentah = file_get_contents('beku.json');
mesti(hash('sha256', $mentah) === '126752e463163f2de98e4196fbeb7a356e61d4aabf66ad4d0493407f54b1f0ba', 'Cap input');
$input = json_decode($mentah, true, 64, JSON_THROW_ON_ERROR);
$k = YearStructureProvider56::$bersama = new BootstrapKernel();
$api = $hari = [];
foreach ($input['konteks'] as $i => $konteks) {
    $h = $hari[$i] = $konteks['hari'];
    $tahun = $saksi = [];
    YearStructureProvider56::$data[$h] = $konteks['rekod'];
    foreach ($konteks['rekod'] as $n => $r) {
        $tahun[$n] = $r['tahun'];
        $saksi[$n] = ['calculation_jdn' => $h, 'source_commit' => CanonicalJdnBoundary56::SOURCE_COMMIT,
                      'year' => $r['tahun']];
    }
    $api[$i] = new Stage56OptInDateTupleApi56($k, $h, CanonicalJdnBoundary56::SOURCE_COMMIT,
        $saksi[5000], $saksi[5000], $tahun, $tahun, $saksi, $input['pintu']);
}
$beku = hash('sha256', serialize(YearStructureProvider56::$data));
foreach (['AB' => [0,1], 'BA' => [1,0]] as $tag => $arah) {
    $julat = $tag === 'AB' ? range(-13339657,-13328341) : range(-13328341,-13339657);
    foreach (array_chunk($julat,9) as $t) {
        foreach ($arah as $i) {
            kelompok($tag,$api[$i],$hari[$i],$t);
        }
    }
}
foreach ([range(-13340403,-13339658),range(-13328340,-13326467)] as $julat) {
    foreach (array_chunk($julat,9) as $t) {
        kelompok('luar',$api[0],$hari[0],$t);
    }
}
foreach ([0,1] as $i) {
    foreach ([4999,5000,5001] as $j => $n) {
        $t = [-13339000,-13334000,-13330000];
        $akhir = array_splice($t,$j,1);
        $t[] = $akhir[0];
        foreach (['silang' => 'STAGE56_API_CUTLET_PARTITION_TOTAL', 'tenun' => 'STAGE56_API_WEAVING_ID'] as $tag => $kod) {
            YearStructureProvider56::$suntikan = [$hari[$i],$n,$tag,$hari[1-$i]];
            kelompok($tag,$api[$i],$hari[$i],$t,$kod);
            YearStructureProvider56::$suntikan = null;
            foreach ([$i,1-$i] as $l) {
                kelompok('pulih',$api[$l],$hari[$l],
                         [-13332034,-13332033,-13336711,-13336710,-13336278,-13336277,-13333901,-13333901,-13339000]);
            }
        }
    }
}
mesti(hash('sha256', serialize(YearStructureProvider56::$data)) === $beku, 'Struktur berubah');
mesti(memory_get_peak_usage(true) <= 536870912, 'Had memori');
