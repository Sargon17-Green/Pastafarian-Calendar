<?php
declare(strict_types=1);

/**
 * QA-only opt-in bridge for the three qualified full source shapes.
 * No changes to the production ranker/provider/default backend.
 * Candidate gate: 4999/5001 run 46198178079; 5000 reconstructed run 46496092096.
 * 5000 is reconstructed evidence, not historical evidence.
 * Never use in production until the separate provider gate is accepted.
 */
final class Stage56GmpQaAdapter
{
    private const WORKER_SHA = 'd5d60ffdfb94540f3db56a6d220f8ea65a9e6ee7264f0016ed609ab57409803a';
    private const COUNTS = [
        'a092a613e33081084cf685467877dc49c00f6a403826e6a9fa81159e25a7a95e' => '21b3283a6083ed085deb3d0da4b85b992794159f306c33ab314f2be46fc25b34',
        '6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134' => '2be2742413ac1c6f9ad5a26fe01acb053b94ee8d1580307484f58b2c28d0859c',
        '7a6dfeded28c46b96de176bbe836802c7f80b03aaa2a614401991add6afcc7c6' => '2c3dc8d8096e6e826772e9560af837fcb301d66117fe3395fc4081b0c62236be',
    ];
    private static bool $loaded = false;
    private ?SourceShapeGmpRanker $engine = null;
    private ?array $shape = null;
    private ?GMP $total = null;

    public function __construct()
    {
        if (!extension_loaded('gmp')) throw new RuntimeException('QA_GMP_MISSING');
        if (self::$loaded) return;
        if (class_exists('SourceShapeGmpRows',false) || class_exists('SourceShapeGmpRanker',false))
            throw new RuntimeException('QA_GMP_CLASS_COLLISION');
        $source = file_get_contents(__DIR__.'/source_shape_gmp_worker.php');
        if (!is_string($source) || !hash_equals(self::WORKER_SHA,hash('sha256',$source)))
            throw new RuntimeException('QA_GMP_WORKER_LOCK');
        $start = strpos($source,'final class SourceShapeGmpRows');
        $end = strpos($source,"\n".'$smallSelftest = null;');
        if ($start === false || $end === false || $end <= $start)
            throw new RuntimeException('QA_GMP_CLASS_BOUNDARIES');
        // Same exact declaration extraction used in the accepted full candidate gate.
        eval(substr($source,$start,$end-$start));
        self::$loaded = true;
    }

    private function engine(array $lengths): SourceShapeGmpRanker
    {
        if (!array_is_list($lengths) || count($lengths)<3 || count($lengths)>47)
            throw new InvalidArgumentException('QA_GMP_SHAPE');
        foreach ($lengths as $n)
            if (!is_int($n) || $n<4 || $n>123) throw new InvalidArgumentException('QA_GMP_LENGTH');
        if (array_sum($lengths)>5778) throw new InvalidArgumentException('QA_GMP_DEPTH');
        $key=hash('sha256',implode(',',$lengths));
        if (!isset(self::COUNTS[$key])) throw new InvalidArgumentException('QA_GMP_UNQUALIFIED_SHAPE');
        if ($this->engine===null || $this->shape!==$lengths) {
            // Release old rows before constructing the next qualified shape.
            $this->engine=null; $this->total=null; $this->shape=null;
            $next=new SourceShapeGmpRanker($lengths);
            $total=$next->count();
            $digest=hash('sha256',json_encode(gmp_strval($total),JSON_THROW_ON_ERROR));
            if (!hash_equals(self::COUNTS[$key],$digest))
                throw new RuntimeException('QA_GMP_COUNT_WITNESS');
            $this->engine=$next; $this->total=$total; $this->shape=$lengths;
        }
        return $this->engine;
    }

    public function count(array $lengths): \Pastafari\Stage01\BigInt
    {
        $this->engine($lengths);
        return \Pastafari\Stage01\BigInt::fromString(gmp_strval($this->total));
    }

    public function unrank(array $lengths, \Pastafari\Stage01\BigInt $rank): array
    {
        $engine=$this->engine($lengths);
        $r=gmp_init($rank->toString(),10);
        if (gmp_cmp($r,1)<0 || gmp_cmp($r,$this->total)>0)
            throw new InvalidArgumentException('QA_GMP_RANK_RANGE');
        $depth=array_sum($lengths);
        $u=$engine->unrankPrefix($r,$depth);
        $word=$u['prefix'];
        if (!array_is_list($word) || count($word)!==$depth ||
            gmp_cmp($u['residual_rank'],1)!==0 || gmp_cmp($u['completion_count'],1)!==0)
            throw new RuntimeException('QA_GMP_UNRANK_COMPLETION');
        $this->validateZeroWord($lengths,$word);
        return array_map(static fn(int $id):int=>$id+1,$word);
    }

    public function rank(array $lengths,array $word): \Pastafari\Stage01\BigInt
    {
        $engine=$this->engine($lengths);
        if (!array_is_list($word) || count($word)!==array_sum($lengths))
            throw new InvalidArgumentException('QA_GMP_WORD_DEPTH');
        $zero=[];
        foreach ($word as $id) {
            if (!is_int($id) || $id<1 || $id>count($lengths))
                throw new InvalidArgumentException('QA_GMP_WORD_ID');
            $zero[]=$id-1;
        }
        $this->validateZeroWord($lengths,$zero);
        $a=$engine->rankPrefix($zero);
        if (gmp_cmp($a['completion_count'],1)!==0 ||
            gmp_cmp($a['rank_start'],1)<0 || gmp_cmp($a['rank_start'],$this->total)>0)
            throw new RuntimeException('QA_GMP_RANK_COMPLETION');
        return \Pastafari\Stage01\BigInt::fromString(gmp_strval($a['rank_start']));
    }

    private function validateZeroWord(array $lengths,array $word):void
    {
        $n=count($lengths); $freq=array_fill(0,$n,0); $first=[]; $last=[];
        foreach ($word as $i=>$id) {
            if (!is_int($id) || $id<0 || $id>=$n) throw new InvalidArgumentException('QA_GMP_WORD_ID');
            ++$freq[$id]; if (!isset($first[$id])) $first[$id]=$i; $last[$id]=$i;
        }
        if ($freq!==$lengths) throw new InvalidArgumentException('QA_GMP_MULTIPLICITY');
        for ($i=1;$i<$n;++$i)
            if ($first[$i-1]>=$first[$i] || $last[$i-1]>=$last[$i])
                throw new InvalidArgumentException('QA_GMP_OCCURRENCE_ORDER');
    }
}
