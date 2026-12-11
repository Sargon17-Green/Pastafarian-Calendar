#!/usr/bin/env python3
"""ክፍለተ ተረፋት በባይት፤ Host QA ባሕቲቱ፡ አኮ SM83 PASS።"""
from hashlib import sha256
import json
from math import gcd
import os
from pathlib import Path
import random
import subprocess
import time


def step(remainder, byte, divisor):
    quotient = 0
    for bit in range(7, -1, -1):
        remainder = 2 * remainder + ((byte >> bit) & 1)
        quotient *= 2
        if remainder >= divisor:
            remainder -= divisor
            quotient += 1
    return quotient, remainder


def divide(data, bits, divisor):
    if not 1 <= divisor <= 5778 or len(data) != (bits + 7) // 8:
        raise ValueError('E_INPUT')
    width, mask = len(data), (1 << (1 + (bits - 1) % 8)) - 1
    if data[-1] & ~mask or all(x == (mask if i == width - 1 else 255) for i, x in enumerate(data)):
        raise ValueError('E_CANONICAL')
    remainder = 0
    for byte in reversed(data):
        _, remainder = step(remainder, byte, divisor)
    modulus_remainder = 0
    for _ in range(bits):
        modulus_remainder = 2 * modulus_remainder + 1
        if modulus_remainder >= divisor:
            modulus_remainder -= divisor
    target = 0 if remainder == 0 else divisor - remainder
    k = cycle = 0
    for i in range(1, divisor):
        cycle += modulus_remainder
        if cycle >= divisor:
            cycle -= divisor
        if cycle == 0:
            raise ValueError('E_NONUNIT')
        if cycle == target:
            k = i
    if target and not k:
        raise AssertionError('E_CYCLE')
    output, carry, max_carry = bytearray(width + 2), 0, 0
    for i, byte in enumerate(data):
        t = byte + k * (mask if i == width - 1 else 255) + carry
        output[i], carry = t & 255, t >> 8
        max_carry = max(max_carry, carry)
        assert carry < divisor and t < 256 * divisor
    output[width], output[width + 1] = carry & 255, carry >> 8
    remainder = 0
    for i in range(width + 1, -1, -1):
        output[i], remainder = step(remainder, output[i], divisor)
    assert remainder == 0 and output[width:] == b'\0\0' and not output[width - 1] & ~mask
    return bytes(output[:width]), {'k': k, 'maxCarry': max_carry, 'modulusBits': bits,
        'cycleSteps': divisor - 1, 'divideBitSteps': 8 * (2 * width + 2),
        'numeratorBytes': width + 2, 'multiplyBytes': width}


def suite():
    started, accepted, rejected = time.monotonic(), 0, 0
    invalid = [(b'\0', 8, 0), (b'\0', 8, 5779), (b'', 8, 1),
               (b'\xff', 8, 1), (b'\x80', 7, 1)]
    for data, bits, divisor in invalid:
        try:
            divide(data, bits, divisor)
        except ValueError:
            pass
        else:
            raise AssertionError('E_REJECTION')
    for bits in range(2, 9):
        modulus = (1 << bits) - 1
        for d in range(1, 32):
            unit = gcd(d, modulus) == 1
            for x in range(modulus):
                data = x.to_bytes((bits + 7) // 8, 'little')
                try:
                    result, _ = divide(data, bits, d)
                except ValueError as exc:
                    assert not unit and str(exc) == 'E_NONUNIT'
                    rejected += 1
                else:
                    assert unit and int.from_bytes(result, 'little') == x * pow(d, -1, modulus) % modulus
                    accepted += 1
    rng, rows, units = random.Random(0x444956), [], 0
    for bits in (7927, 7949, 7993, 8009):
        modulus = (1 << bits) - 1
        for d in range(1, 5779):
            assert gcd((pow(2, bits, d) - 1) % d, d) == 1
            units += 1
        for d in (1, 2, 3, 255, 256, 257, 5777, 5778):
            for x in (0, 1, modulus - 1, rng.randrange(modulus)):
                data = x.to_bytes((bits + 7) // 8, 'little')
                result, metrics = divide(data, bits, d)
                oracle = x * pow(d, -1, modulus) % modulus
                assert int.from_bytes(result, 'little') == oracle
                rows.append({'bits': bits, 'divisor': d, 'inputSHA256': sha256(data).hexdigest(),
                    'outputSHA256': sha256(result).hexdigest(), **metrics})
                assert time.monotonic() - started < 120
    return {'schema': 'sm83-modular-division-byte-contract-v1', 'result': 'PASS',
        'smallAccepted': accepted, 'smallNonunitRejected': rejected,
        'invalidRejected': len(invalid),
        'fourTightUnits': units, 'fullWidthCases': len(rows), 'records': rows,
        'maxNumeratorBytes': max(x['numeratorBytes'] for x in rows),
        'nativeExecuted': False, 'stage1Accepted': False}


if __name__ == '__main__':
    output = Path('build/v32_modular_division_bytes')
    output.mkdir(parents=True, exist_ok=True)
    source = os.environ.get('GITHUB_SHA') or subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    try:
        result = suite()
    except Exception as exc:
        (output / 'RESULT.json').write_text(json.dumps({'result': 'FAIL', 'sourceSHA': source, 'error': repr(exc), 'nativeExecuted': False}) + '\n')
        raise
    result['sourceSHA'] = source
    result['sourceSHA256'] = sha256(Path(__file__).read_bytes()).hexdigest()
    (output / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
    (output / 'SOURCE_SHA').write_text(source + '\n')
    (output / Path(__file__).name).write_bytes(Path(__file__).read_bytes())
    (output / 'SHA256SUMS').write_text(''.join(sha256((output / n).read_bytes()).hexdigest() + '  ' + n + '\n' for n in ['RESULT.json', 'SOURCE_SHA', Path(__file__).name]))
    print('HOST_V32_MODULAR_DIVISION=' + json.dumps({k: v for k, v in result.items() if k != 'records'}))
