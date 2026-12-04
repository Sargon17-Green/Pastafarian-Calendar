<?php
declare(strict_types=1);

require_once dirname(__DIR__) . '/src/BigInt.php';

use Pastafari\Stage01\BigInt;

function expectDecimal(BigInt $actual, string $expected, string $label): void
{
    $got = $actual->toString();
    if ($got !== $expected) {
        throw new RuntimeException($label . ' expected=' . $expected . ' actual=' . $got);
    }
}

$base32 = BigInt::fromString('1' . str_repeat('0', 9 * 32));
$base33 = BigInt::fromString('1' . str_repeat('0', 9 * 33));
$base65 = BigInt::fromString('1' . str_repeat('0', 9 * 65));
$base98 = BigInt::fromString('1' . str_repeat('0', 9 * 98));

expectDecimal($base32->mul($base32), '1' . str_repeat('0', 9 * 64), 'B32_TIMES_B32');
expectDecimal($base33->mul($base65), $base98->toString(), 'B33_TIMES_B65');
expectDecimal($base33->neg()->mul($base65), $base98->neg()->toString(), 'NEGATIVE_LEFT');
expectDecimal($base33->mul($base65->neg()), $base98->neg()->toString(), 'NEGATIVE_RIGHT');
expectDecimal($base33->neg()->mul($base65->neg()), $base98->toString(), 'NEGATIVE_BOTH');
expectDecimal(BigInt::fromInt(0)->mul($base65), '0', 'ZERO_LEFT');
expectDecimal($base33->mul(BigInt::fromInt(0)), '0', 'ZERO_RIGHT');

$a = $base33->add(BigInt::fromInt(1));
$b = $base65->add(BigInt::fromInt(2));
$expectedCross = $base98
    ->add($base33)
    ->add($base33)
    ->add($base65)
    ->add(BigInt::fromInt(2));
$product = $a->mul($b);
expectDecimal($product, $expectedCross->toString(), 'ASYMMETRIC_CROSS_TERMS');

$c = BigInt::fromInt(-7);
expectDecimal($c->add($product), $c->add($expectedCross)->toString(), 'SIGNED_C_PLUS_AB');
expectDecimal($c->sub($product), $c->sub($expectedCross)->toString(), 'SIGNED_C_MINUS_AB');
expectDecimal($c->addProduct56($a, $b, false), $c->add($expectedCross)->toString(), 'ADD_PRODUCT56_ORIGINAL_FALLBACK');
expectDecimal($product->sub($product), '0', 'CANCELLATION');

echo "LULUS bigint_karatsuba_sparse_regression kes=12\n";
