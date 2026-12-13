#!/usr/bin/env python3
"""Незалежний хронологічний еталон. Повторно використано лише прийнятий набір напрямлених випадків."""
import sys
from pathlib import Path
from stage06_discovery03_audit import fixtures

def audit(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    actual = [tuple(map(int, s.split("|")[1:])) for s in lines if s.startswith("CASE|")]
    expected = [(c,t,legacy,abs(t-c)+1) for c,t,legacy,_ in fixtures()]
    if actual != expected or len(actual) != 42:
        raise SystemExit("Розбіжність при порівнянні на етапі 7")
    if "NATIVE_EXIT=0" not in lines or "STAGE_07_PATCH_03_RESULT=PASS" not in lines:
        raise SystemExit("Відсутнє підтвердження нативної перевірки")
    if sum(legacy != corrected for _,_,legacy,corrected in actual) != 26:
        raise SystemExit("Змінилася кількість історичних розбіжностей")
    if any(c == t and corrected != 1 for c,t,_,corrected in actual):
        raise SystemExit("Розбіжність для того самого дня")
    for a,b in zip(actual[::2],actual[1::2]):
        if a[:2] != b[:2][::-1] or a[2:] != b[2:]:
            raise SystemExit("Розбіжність при зміні напрямку")
    print("STAGE_07_DIFFERENTIAL=42/42; HISTORICAL_DIVERGENCES=26; CONTROLS=16")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage07_patch03_audit.py NATIVE_LOG")
    audit(sys.argv[1])
