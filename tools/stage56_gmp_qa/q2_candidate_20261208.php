<?php
declare(strict_types=1);
// Q2 sahaja: calon tidak membaca oracle, ZIP asal atau hasil jangkaan.
function wajib(bool $ok,string $why):void {
    if (!$ok) throw new RuntimeException('Q2_'.$why);
}
function blob(string $path):string {
    $bytes=file_get_contents($path);
    wajib(is_string($bytes),'FILE');
    return sha1('blob '.strlen($bytes)."\0".$bytes);
}
wajib(count($argv)===4,'USAGE_ROOT_INPUT_OUTPUT');
$root=realpath($argv[1]);
wajib(is_string($root) && PHP_INT_SIZE===8 && PHP_VERSION==='8.3.37' && !extension_loaded('gmp'),'RUNTIME');
wajib(blob($root.'/src/BigInt.php')==='049bdf73242b24a51357da1ab832df6c92c69d83','BIGINT');
wajib(blob($root.'/src/Patches/MonthWeavingInterleaving56.php')==='a522a7b18a48a711da4b1803aa75da86802255c0','LIFETIME');
wajib(blob($root.'/src/SourceLanguageCatalog.php')==='e01ddb69525e866bad46b943189c3f5050750a03','CATALOG');
require_once $root . '/src/BigInt.php';
require_once $root . '/src/SourceLanguageCatalog.php';
require_once $root . '/src/BootstrapInfrastructure.php';
require_once $root . '/src/Legacy/LegacyRemainder.php';
require_once $root . '/src/Legacy/LegacyDayTag.php';
require_once $root . '/src/Legacy/LegacyDistance.php';
require_once $root . '/src/Legacy/LegacyStoneMutation.php';
require_once $root . '/src/Legacy/LegacyHiddenBackward.php';
require_once $root . '/src/Legacy/LegacyVisiblePrior.php';
require_once $root . '/src/Legacy/LegacyVisibleGrind.php';
require_once $root . '/src/Legacy/LegacyPermutationUnrank0.php';
require_once $root . '/src/Legacy/LegacyBowlPermutation.php';
require_once $root . '/src/Legacy/LegacyBowlFactory.php';
require_once $root . '/src/Legacy/LegacyFixedPositionPours.php';
require_once $root . '/src/Legacy/LegacyInPlaceBowlStir.php';
require_once $root . '/src/Patches/SavePatch01.php';
require_once $root . '/src/Patches/FoundationScarPatch02.php';
require_once $root . '/src/Patches/DistanceCountPatch03.php';
require_once $root . '/src/Patches/StonePatch04.php';
require_once $root . '/src/Patches/HiddenNearnessPatch05.php';
require_once $root . '/src/Patches/PriorAccessPatch06.php';
require_once $root . '/src/Patches/GrindTablePatch07.php';
require_once $root . '/src/Patches/PermutationPatch08.php';
require_once $root . '/src/Patches/PoursAliasPatch09.php';
require_once $root . '/src/Patches/BowlShadowPatch10.php';
require_once $root . '/src/Legacy/LegacyOverwrittenOrder11.php';
require_once $root . '/src/Legacy/LegacyNumericSuccessor12.php';
require_once $root . '/src/Patches/OrderLatchPatch11.php';
require_once $root . '/src/Patches/NextBowlOrderPatch12.php';
require_once $root . '/src/Legacy/LegacyNoRejection13.php';
require_once $root . '/src/Patches/RejectionSamplingPatch13.php';
require_once $root . '/src/Legacy/LegacyBigEndianDigits14.php';
require_once $root . '/src/Patches/BigEndianDigitsPatch14.php';
require_once $root . '/src/Legacy/LegacyMissingThirdDigit15.php';
require_once $root . '/src/Patches/ThirdDigitPatch15.php';
require_once $root . '/src/Legacy/LegacyMissingFourthDigit16.php';
require_once $root . '/src/Patches/FourthDigitPatch16.php';
require_once $root . '/src/Legacy/LegacyMissingFifthDigit17.php';
require_once $root . '/src/Legacy/LegacyYearJumpGuess18.php';
require_once $root . '/src/Patches/FifthDigitPatch17.php';
require_once $root . '/src/Patches/SequentialYearWalkPatch18.php';
require_once $root . '/src/Patches/GateIndexContinuityPatch19.php';
require_once $root . '/src/Patches/GateDayCoherencePatch20.php';
require_once $root . '/src/Patches/AnchorIdentityPatch21.php';
require_once $root . '/src/Patches/CanonicalAdjacentPatch22.php';
require_once $root . '/src/BootstrapKernel.php';
require_once $root . '/src/Patches/DateTuplePatch23.php';
foreach (['YearStructureSlices56','MonthWeavingFrontier56','MonthWeavingAdjoint56',
    'MonthWeavingRanker56','UnboundedUniformChoice56','ContextualYear5000Anchor56',
    'CanonicalJdnBoundary56','YearStructureProvider56'] as $class) {
    require_once $root.'/src/Patches/'.$class.'.php';
}
foreach (get_included_files() as $file) {
    wajib(!str_contains($file,'/tests/oracle/'),'ORACLE_LOADED');
}
use Pastafari\Stage01\BootstrapKernel;
use Pastafari\Stage01\SourceLanguageCatalog;
use Pastafari\Stage01\Patches\DateTuplePatch23;
use Pastafari\Stage01\Patches\YearStructureProvider56;
const SOURCE='cc2cf0b422757a5e7c33218ce30cffa8f99c6786';
const C=-13334246;
const FIELDS=['number','openGateIndex','closeGateIndex','openGateDay','closeGateDay'];
function rekod(array $y):array {
    wajib(count($y)===5,'YEAR_SHAPE');
    $r=[];
    foreach(FIELDS as $k) { wajib(is_int($y[$k]??null),'YEAR_FIELD'); $r[$k]=$y[$k]; }
    return $r;
}
$raw=file_get_contents($argv[2]);
wajib(is_string($raw) && hash('sha256',$raw)==='ea0482d2c9777766f06e4fbf6c28d4de145cb1fa0e2ae9b822e2601fd314cb6e','INPUT_PIN');
$in=json_decode($raw,true,512,JSON_THROW_ON_ERROR);
wajib($in['project_id']==='PC-BRANCH-PHP-MALAY' && $in['source_commit']===SOURCE &&
    $in['calculation_jdn']===C && $in['status']==='Q2_INPUT_ONLY_NOT_ACCEPTANCE','IDENTITY');
$p=$t=[];
foreach([4999,5000,5001] as $i=>$n) {
    $p[$n]=rekod($in['proposed_years'][$i]); $t[$n]=rekod($in['trusted_years'][$i]);
    wajib($p[$n]['number']===$n && $p[$n]===$t[$n],'YEAR_IDENTITY');
}
$before=serialize([$p,$t,$in]);
$gates=$in['gate_positions'];
$gate=static function(int $i) use($gates):int {
    wajib(is_int($gates[$i]??null),'GATE_RANGE'); return $gates[$i];
};
$envelope=static fn(array $y):array=>['calculation_jdn'=>C,'source_commit'=>SOURCE,'year'=>$y];
$anchor=$envelope($p[5000]);
$trustedAnchor=static function(int $c) use($t,$envelope):array {
    wajib($c===C,'ANCHOR_CONTEXT'); return $envelope($t[5000]);
};
$trustedYear=static function(int $c,int $n) use($t,$envelope):array {
    wajib($c===C && isset($t[$n]),'TRUSTED_YEAR'); return $envelope($t[$n]);
};
$counts=['pn'=>0,'pp'=>0,'cn'=>0,'cp'=>0,'provider'=>0];
$pn=static function(array $y) use($p,&$counts):array {
    ++$counts['pn']; $n=$y['number']; wajib(isset($p[$n+1]) && $p[$n]===rekod($y),'PROPOSED_NEXT'); return $p[$n+1];
};
$pp=static function(array $y) use($p,&$counts):array {
    ++$counts['pp']; $n=$y['number']; wajib(isset($p[$n-1]) && $p[$n]===rekod($y),'PROPOSED_PREVIOUS'); return $p[$n-1];
};
$cn=static function(array $y) use($t,&$counts):array {
    ++$counts['cn']; $n=$y['number']; wajib(isset($t[$n+1]) && $t[$n]===rekod($y),'CANONICAL_NEXT'); return $t[$n+1];
};
$cp=static function(array $y) use($t,&$counts):array {
    ++$counts['cp']; $n=$y['number']; wajib(isset($t[$n-1]) && $t[$n]===rekod($y),'CANONICAL_PREVIOUS'); return $t[$n-1];
};
$trusted=static fn():array=>$t[5000];
$kernel=new BootstrapKernel();
$provider=new YearStructureProvider56($kernel,SOURCE);
$patch=new DateTuplePatch23();
$cache=[]; $digests=[]; $choices=[]; $builds=[]; $keys=[];
$provide=static function(array $year) use($provider,$anchor,$trustedAnchor,$trustedYear,$gate,
        &$cache,&$digests,&$choices,&$builds,&$keys,&$counts):array {
    ++$counts['provider']; $y=rekod($year); $n=$y['number'];
    $key=hash('sha256',serialize([C,SOURCE,$y]));
    if(!isset($cache[$key])) {
        wajib(!isset($builds[$n]),'REBUILD');
        $events=[];
        $observer=static function(string $kind,string $stage,array $meta) use(&$events):void {
            if($kind==='end' && str_ends_with($stage,'_choice')) {
                wajib(($meta['status']??null)==='ok','CHOICE_STATUS');
                $events[]=['stage'=>$stage,'bowl'=>$meta['bowl'],'seal'=>$meta['seal'],
                    'count'=>$meta['count'],'rank'=>$meta['rank']];
            }
        };
        $s=$provider->buildVerified(C,$anchor,$trustedAnchor,$y,$trustedYear,$gate,$observer);
        wajib(count($events)===7,'CHOICES');
        $last=$y['openGateDay']; $ids=[];
        foreach($s['cutlets'] as $row) {
            wajib($row['firstDay']===$last+1 && $row['lastDay']===$gate($row['closeGateIndex']) &&
                $row['firstDay']===$gate($row['openGateIndex'])+1,'CUTLET_GATE');
            $last=$row['lastDay']; $ids[]=$row['canonicalIndex'];
        }
        wajib($last===$y['closeGateDay'] && count(array_unique($ids))===count($ids),'CUTLET_COVERAGE');
        $first=$end=[]; $freq=array_fill(1,$s['monthCount'],0);
        foreach($s['monthWeaving'] as $i=>$id) {
            wajib(is_int($id) && isset($freq[$id]),'MONTH_ID');
            ++$freq[$id]; $first[$id]??=$i; $end[$id]=$i;
        }
        wajib(array_values($freq)===$s['monthLengths'],'MONTH_COUNTS');
        for($i=2;$i<=$s['monthCount'];++$i) {
            wajib($first[$i-1]<$first[$i] && $end[$i-1]<$end[$i],'MONTH_ORDER');
        }
        wajib(count(array_unique($s['monthNameIndices']))===$s['monthCount'],'MONTH_NAMES');
        // Hanya hasil lengkap dimasukkan ke dalam cache.
        $cache[$key]=$s; $digests[$key]=hash('sha256',serialize($s));
        $choices[$n]=$events; $builds[$n]=1; $keys[$n]=$key;
    }
    wajib(hash('sha256',serialize($cache[$key]))===$digests[$key],'CACHE_MUTATION');
    return $cache[$key];
};
$ukur=static function(int $n,int $target) use($p,$patch,$kernel,$pn,$pp,$gate,$trusted,$cn,$cp,$provide,&$counts,&$cache,&$keys):array {
    $y=$p[$n]; $o=$y['openGateDay']; $cl=$y['closeGateDay'];
    wajib($o<$target && $target<=$cl,'TARGET_RANGE');
    $old=$counts;
    $tuple=$patch->calendarDate($kernel,C,$target,$p[5000],$pn,$pp,$gate,$trusted,$cn,$cp,$provide,abs($n-5000));
    $delta=[]; foreach($counts as $k=>$v) $delta[$k]=$v-$old[$k];
    wajib($delta===['pn'=>(int)($n===5001),'pp'=>(int)($n===4999),
        'cn'=>(int)($n===5001),'cp'=>(int)($n===4999),'provider'=>1],'CALL_COUNTS');
    $s=$cache[$keys[$n]]; $ci=null;
    foreach($s['cutlets'] as $row) if($row['firstDay']<=$target && $target<=$row['lastDay']) $ci=$row['canonicalIndex'];
    $mi=$s['monthNameIndices'][$s['monthWeaving'][$target-$o-1]-1];
    wajib(is_int($ci) && $tuple[1]===SourceLanguageCatalog::cutletName($ci) &&
        $tuple[3]===SourceLanguageCatalog::monthName($mi),'CATALOG_OUTPUT');
    return ['target'=>$target,'tuple'=>$tuple,'cutlet_index'=>$ci,'month_index'=>$mi,'calls'=>$delta];
};
$records=[];
foreach($in['targets'] as $i=>$target) {
    $n=4999+intdiv($i,3); $y=$p[$n]; $o=$y['openGateDay']; $cl=$y['closeGateDay'];
    wajib($target===[$o+1,$o+intdiv($cl-$o,2),$cl][$i%3],'TARGET');
    $records[]=$ukur($n,$target);
}
$seams=[];
foreach([4999,5000,5001] as $n) {
    $rows=$cache[$keys[$n]]['cutlets'];
    for($i=1;$i<count($rows);++$i) {
        $l=$rows[$i-1]; $r=$rows[$i];
        $g=$l['lastDay'];
        wajib($g+1===$r['firstDay'] && $l['closeGateIndex']===$r['openGateIndex'],'SEAM_BOUNDARY');
        $a=$ukur($n,$g); $b=$ukur($n,$g+1);
        wajib($a['cutlet_index']===$l['canonicalIndex'] && $b['cutlet_index']===$r['canonicalIndex'] &&
            $a['tuple'][2]===$g-$l['firstDay']+1 && $b['tuple'][2]===1,'SEAM_TUPLE');
        $seams[]=['year'=>$n,'gate_index'=>$l['closeGateIndex'],'records'=>[$a,$b]];
    }
}
wajib(count($records)===9 && count($builds)===3 && serialize([$p,$t,$in])===$before,'FINAL_COVERAGE');
$structures=[];
foreach($keys as $n=>$key) {
    wajib(hash('sha256',serialize($cache[$key]))===$digests[$key],'FINAL_CACHE');
    $structures[$n]=$cache[$key];
}
$out=['status'=>'Q2_CANDIDATE_ONLY_NOT_ACCEPTANCE','source_commit'=>SOURCE,'calculation_jdn'=>C,
    'records'=>$records,'internal_seams'=>$seams,'structures'=>$structures,'choices'=>$choices,'builds'=>$builds,'counts'=>$counts,
    'peak_php_bytes'=>memory_get_peak_usage(true)];
$f=fopen($argv[3],'xb'); wajib(is_resource($f),'OUTPUT');
$json=json_encode($out,JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE)."\n";
wajib(fwrite($f,$json)===strlen($json) && fclose($f),'WRITE');
echo "Q2_CANDIDATE_ONLY targets=9 builds=3 seams=".count($seams)."\n";
