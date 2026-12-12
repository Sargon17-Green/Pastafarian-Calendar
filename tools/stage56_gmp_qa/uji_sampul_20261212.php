<?php
declare(strict_types=1);

use Pastafari\Stage01\BootstrapKernel;
use Pastafari\Stage01\Patches\Stage56OptInDateTupleApi56;

function pastikan(bool $ok, string $sebab): void {
    if (!$ok) throw new RuntimeException($sebab);
}

function uji(array $args): array {
    pastikan(count($args) === 4 && PHP_VERSION === '8.3.37' && PHP_INT_SIZE === 8, 'INPUT');
    require_once $args[1].'/tests/bootstrap.php';
    foreach (['CanonicalJdnBoundary56','ContextualYear5000Anchor56'] as $nama) {
        require_once $args[1].'/src/Patches/'.$nama.'.php';
    }
    require_once __DIR__.'/../../src/Patches/Stage56YearStructureValidator56.php';
    require_once __DIR__.'/../../src/Patches/Stage56OptInDateTupleApi56.php';
    require_once __DIR__.'/SampulPintuQa56.php';
    $asal = json_decode(file_get_contents($args[2]), true, 512, JSON_THROW_ON_ERROR);
    $rujukan = json_decode(file_get_contents($args[3]), true, 512, JSON_THROW_ON_ERROR);
    pastikan(count($asal['contexts']) === 6 && count($rujukan) === 6, 'ENAM');
    $peta = $asal['gate_positions'];
    $tetap = array_intersect_key($peta, array_flip(range(-12, 14)));
    $hasil = [];
    foreach ($asal['contexts'] as $i => $kes) {
        $c = $kes['calculation_jdn'];
        $s = $rujukan[$i];
        $tahun = array_column(array_column($kes['selection'], 'year'), null, 'number');
        $lo = $tahun[4999]['openGateIndex'];
        $hi = $tahun[5001]['closeGateIndex'];
        $p = array_filter($peta, static fn(int $k): bool => $k >= $lo && $k <= $hi, ARRAY_FILTER_USE_KEY);
        $sah = SampulPintuQa56::sahkan($c, $tahun, $p, $s);
        $luar = array_keys(array_diff_key($sah, $tetap));
        $bungkus = static fn(array $y): array => ['year'=>$y,'source_commit'=>$s['source_commit'],'calculation_jdn'=>$c];
        $dipercayai = array_map($bungkus, $s['years']);
        $sebab = null;
        try {
            new Stage56OptInDateTupleApi56(new BootstrapKernel(), $c, $s['source_commit'],
                $bungkus($tahun[5000]), $dipercayai[5000], $tahun, $s['years'], $dipercayai, $tetap, 1);
        } catch (InvalidArgumentException $e) {
            $sebab = $e->getMessage();
        }
        pastikan($sebab === ($luar ? 'STAGE56_API_GATE_MISSING_OR_TYPE' : null), 'KEPUTUSAN_API');
        $tolak = static function (string $kod, array $y, array $g, array $r) use ($c): void {
            try {
                SampulPintuQa56::sahkan($c, $y, $g, $r);
            } catch (InvalidArgumentException $e) {
                pastikan($e->getMessage() === $kod, 'SEBAB_'.$kod);
                return;
            }
            throw new RuntimeException('TIDAK_DITOLAK_'.$kod);
        };
        $tolak('KONTEKS', $tahun, $p, $rujukan[($i+1)%6]);
        $r = $s; $r['source_commit'] = str_repeat('0', 40);
        $tolak('SUMBER', $tahun, $p, $r);
        $g = $p; unset($g[$lo]);
        $tolak('BIL_PINTU', $tahun, $g, $s);
        $g = $p; $g[$hi+1] = $g[$hi]+100;
        $tolak('BIL_PINTU', $tahun, $g, $s);
        $g = $p; unset($g[$lo+1]); $g[$hi+1] = $g[$hi]+100;
        $tolak('INDEKS', $tahun, $g, $s);
        $g = $p; ++$g[$lo+1];
        $tolak('HARI', $tahun, $g, $s);
        $y = $tahun; ++$y[4999]['openGateDay'];
        $tolak('IDENTITI', $y, $p, $s);
        $y = $tahun; $r = $s; --$y[4999]['closeGateDay']; --$r['years'][4999]['closeGateDay'];
        $tolak('JAHITAN', $y, $p, $r);
        pastikan(SampulPintuQa56::sahkan($c,$tahun,$p,$s) === $sah, 'PEMULIHAN');
        $hasil[] = ['calculation_jdn'=>$c, 'first'=>$lo, 'last'=>$hi, 'count'=>count($sah),
            'outside'=>$luar, 'legacy_error'=>$sebab, 'negative_controls'=>8, 'recovery'=>true];
    }
    return ['project_id'=>'PC-BRANCH-PHP-MALAY', 'stage56_accepted'=>false, 'contexts'=>$hasil,
        'status'=>'SAMPUL_QA_PASS'];
}

try { echo json_encode(uji($argv), JSON_THROW_ON_ERROR), PHP_EOL; }
catch (Throwable $e) { fwrite(STDERR, $e->getMessage().' @ '.$e->getLine().PHP_EOL); exit(2); }
