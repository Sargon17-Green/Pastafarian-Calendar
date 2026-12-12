<?php
declare(strict_types=1);
// QA terpencil: jana peta pintu dan tahun hanya daripada hari pengiraan.
// Tiada bacaan saksi, fixture, oracle ujian atau struktur tahun luar.
use Pastafari\Stage01\BigInt;
use Pastafari\Stage01\BootstrapKernel;
use Pastafari\Stage01\Patches\CanonicalJdnBoundary56;

final class PetaPintuQa56 {
    private const ASAS = -13334246;
    private const SUMBER = 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786';
    private const HAD = 5778;
    private array $pintu = [0 => self::ASAS];
    private int $rendah = 0;
    private int $tinggi = 0;
    public function __construct(private readonly BootstrapKernel $kernel) {}
    private function pilih(int $c, int $t, int $meterai, int $n): int {
        if ($n < 1) throw new RuntimeException('RUANG_PILIHAN_KOSONG');
        $a = CanonicalJdnBoundary56::toPhpJdn($c, self::SUMBER);
        $b = CanonicalJdnBoundary56::toPhpJdn($t, self::SUMBER);
        $r = $this->kernel->chooseRank($a, $b, 1, $meterai, BigInt::fromInt($n))->toIntExact();
        if ($r < 1 || $r > $n) throw new RuntimeException('PANGKAT_LUAR_JULAT');
        return $r;
    }
    private function jarak(int $indeks): int {
        if ($indeks === 0 || count($this->pintu) >= 600) throw new RuntimeException('HAD_PETA_QA');
        return 41 + $this->pilih(self::ASAS, self::ASAS + $indeks, 1, 922);
    }
    public function hari(int $i): int {
        while ($i > $this->tinggi) {
            $k = $this->tinggi + 1;
            $this->pintu[$k] = $this->pintu[$k-1] + $this->jarak($k);
            $this->tinggi = $k;
        }
        while ($i < $this->rendah) {
            $k = $this->rendah - 1;
            $this->pintu[$k] = $this->pintu[$k+1] - $this->jarak($k);
            $this->rendah = $k;
        }
        return $this->pintu[$i];
    }
    private function rekod(int $n, int $a, int $b): array {
        $d = $this->hari($b) - $this->hari($a);
        if ($b-$a < 6 || $d < 252 || $d > self::HAD) throw new RuntimeException('TAHUN_TIDAK_SAH');
        return ['number'=>$n,'openGateIndex'=>$a,'closeGateIndex'=>$b,
            'openGateDay'=>$this->hari($a),'closeGateDay'=>$this->hari($b)];
    }
    private function pilihTahun(array $calon, int $c, int $t, int $meterai): array {
        usort($calon, static fn(array $a,array $b): int =>
            [($a['closeGateDay']-$a['openGateDay']),$a['openGateDay']] <=>
            [($b['closeGateDay']-$b['openGateDay']),$b['openGateDay']]);
        $r = $this->pilih($c,$t,$meterai,count($calon));
        return ['year'=>$calon[$r-1],'candidate_count'=>count($calon),'rank'=>$r];
    }
    public function sauh(int $c): array {
        // Skop percubaan terhad; bukan API bagi konteks arbitrari.
        if (abs($c-self::ASAS)>963) throw new RuntimeException('KONTEKS_QA_LUAR_JULAT');
        $lo=0; $hi=0;
        while ($this->hari($lo)>$c-self::HAD) --$lo;
        while ($this->hari($hi)<$c+self::HAD) ++$hi;
        $calon=[];
        for ($a=$lo;$a<$hi && $this->hari($a)<$c;++$a) {
            for ($b=$a+6;$b<=$hi;++$b) {
                $d=$this->hari($b)-$this->hari($a);
                if ($d>self::HAD) break;
                if ($d>=252 && $this->hari($b)>=$c) $calon[]=$this->rekod(5000,$a,$b);
            }
        }
        return $this->pilihTahun($calon,$c,$c,10);
    }
    public function jiran(int $c,array $y,int $arah): array {
        if ($arah!==1 && $arah!==-1) throw new RuntimeException('ARAH_TIDAK_SAH');
        $tetap=$arah===1 ? $y['closeGateIndex'] : $y['openGateIndex'];
        $t=$this->hari($tetap); $calon=[];
        for ($g=6;$g<=137;++$g) {
            $i=$tetap+$arah*$g;
            $d=abs($this->hari($i)-$t);
            if ($d>self::HAD) break;
            if ($d>=252) $calon[]=$this->rekod($y['number']+$arah,min($i,$tetap),max($i,$tetap));
        }
        return $this->pilihTahun($calon,$c,$t,$arah===1?11:12);
    }
    public function semua(): array { ksort($this->pintu,SORT_NUMERIC); return $this->pintu; }
}
try {
    if ($argc!==3 || $argv[2]!=='-13334246' || PHP_INT_SIZE!==8 || PHP_VERSION!=='8.3.37')
        throw new RuntimeException('INPUT_ATAU_RUNTIME_QA');
    $root=realpath($argv[1]);
    if ($root===false) throw new RuntimeException('SUMBER_PHP_TIADA');
    require_once $root.'/tests/bootstrap.php';
    require_once $root.'/src/Patches/CanonicalJdnBoundary56.php';
    $c=(int)$argv[2]; $p=new PetaPintuQa56(new BootstrapKernel());
    $a=$p->sauh($c); $b=$p->jiran($c,$a['year'],-1); $d=$p->jiran($c,$a['year'],1);
    $hasil=['project_id'=>'PC-BRANCH-PHP-MALAY','calculation_jdn'=>$c,
        'years'=>[$b['year'],$a['year'],$d['year']],
        'selection'=>[$b,$a,$d],'gate_positions'=>(object)$p->semua(),
        'stage56_accepted'=>false,'status'=>'PHP_GENERATION_QA_ONLY'];
    echo json_encode($hasil,JSON_THROW_ON_ERROR|JSON_PRETTY_PRINT),PHP_EOL;
} catch (Throwable $e) { fwrite(STDERR,$e->getMessage().PHP_EOL); exit(2); }
