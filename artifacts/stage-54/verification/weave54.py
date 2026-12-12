"""முதல், இறுதித் தோற்றங்கள் இரண்டும் மாத வரிசைப்படி அமைந்த சொற்கள்."""
from importlib.util import module_from_spec, spec_from_file_location
from math import comb
from pathlib import Path


_path = Path(__file__).resolve().parents[3] / 'artifacts/stage-54/integration/audit54.py'
_spec = spec_from_file_location('_weave54_draw', _path)
_draw = module_from_spec(_spec)
_spec.loader.exec_module(_draw)


def _factors(lengths):
    """ஏற்கெனவே திறந்த மாதங்களின் ஒரே மீதிச் சொல்லை நீட்டிக்கும் வழிகள்."""
    # புதிய மாதத்தின் முதல் எழுத்துக்குப் பின்னால் பழைய எழுத்துகள் x இருந்தால்,
    # புதிய மாதத்தின் இறுதி எழுத்தை அவற்றுக்குப் பின்னால் வைக்க வேண்டும்.
    # மற்ற h−2 எழுத்துகளுக்கு C(x+h−2,h−2) இடத்தேர்வுகள் உள்ளன.
    # அடுத்த மாதத்திற்குக் கிடைக்கும் மொத்த மீதி x+h−1.
    bound = sum(lengths) - len(lengths)
    factors = [[1] * (bound + 1)]
    for h in reversed(lengths):
        bound -= h - 1
        next_values = factors[-1]
        values = []
        count = 0
        choices = 1
        for x in range(bound + 1):
            count += choices * next_values[x + h - 1]
            values.append(count)
            choices = choices * (x + h - 1) // (x + 1)
        factors.append(values)
    return factors


def _unrank(lengths, factors, q):
    """தரவரிசையின் தொடக்கம் ஒன்று. செயலிலுள்ள மாதங்களில் இறுதித் தோற்றம் மட்டும் கட்டுப்படும்."""
    word = []
    remaining = []
    total = 0
    shuffles = 1
    closed = 0
    for _ in range(sum(lengths)):
        # பழைய எழுத்தில் தொடங்கும் எல்லாச் சொற்களும் புதிய மாதத்திற்கு முன்னால்.
        expansions = factors[-1][total - 1] if total else 0
        old_count = shuffles * expansions
        if q > old_count:
            q -= old_count
            month = len(remaining)
            h = lengths[month]
            shuffles *= comb(total + h - 2, h - 2)
            remaining.append(h - 1)
            total += h - 1
            factors.pop()
        else:
            # தொடக்கத்தில் 1..j வரையிலான எழுத்துகளை ஏற்கும் நெசவுகளின்
            # மொத்தத்தை வலமிருந்து குறைக்கிறோம். j மாதத்தில் r எழுத்துகளும்
            # மொத்தம் s எழுத்துகளும் இருந்தால் கடைசி இடம் j-க்கு உரியது.
            # மீதி s−1 இடங்களில் முதலிடம் முந்தைய மாதங்களுக்குக் கிடைக்கும்
            # விகிதம் (s−r)/(s−1). எண்ணிக்கையில் இவ்வகுத்தல் எப்போதும் துல்லியம்.
            index = (q - 1) // expansions
            end = shuffles
            s = total
            month = len(remaining) - 1
            while month > closed:
                r = remaining[month]
                start = end * (s - r) // (s - 1)
                if index >= start:
                    break
                end = start
                s -= r
                month -= 1
            else:
                start = 0
            shuffles = end - start
            q -= start * expansions
            remaining[month] -= 1
            total -= 1
            if remaining[month] == 0:
                if month != closed:
                    raise ArithmeticError('மாத முடிவு வரிசை தவறு')
                closed += 1
        word.append(month + 1)
    if q != 1 or total != 0 or closed != len(lengths) or shuffles != 1:
        raise ArithmeticError('மீதித் தரவரிசை அல்லது மாத எண்ணிக்கை தவறு')
    return word


def weave(lengths, sauce):
    """செல்லும் சொற்களின் எண்ணிக்கை, தேர்ந்த தரவரிசை, முழு மாத நெசவு."""
    lengths = tuple(lengths)
    if not 1 <= len(lengths) <= 47 or any(type(h) is not int or not 2 <= h <= 123
                                          for h in lengths) or sum(lengths) > 5778:
        raise ValueError('மாத நீளங்கள் அனுமதித்த வரம்பில் இல்லை')
    factors = _factors(lengths)
    count = factors[-1][0]
    q = _draw.pick(sauce, 4, 32, count)
    return count, q, _unrank(lengths, factors, q)
