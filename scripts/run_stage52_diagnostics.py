#!/usr/bin/env python3
"""Integrity-preserving launcher for the compressed Stage52 diagnostic."""
from pathlib import Path
import gzip

archive = Path("scripts/stage52_foundation_diagnostics.py.gz")
source = gzip.decompress(archive.read_bytes()).decode("utf-8")

old = '''    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one preimage, found {count}: {old[:100]!r}")
    return text.replace(old, new, 1)
'''
new = '''    if count == 2 and label.endswith(":legal-candidate"):
        first = text.find(old)
        second = text.find(old, first + len(old))
        if first < 0 or second < 0:
            raise RuntimeError(f"{label}: could not isolate legal/apply preimages")
        if "src/pastafari/calendar.gleam" in label:
            second_new = new.replace("product.legal_candidate", "product.apply_move")
        elif "test/reference/calendar.gleam" in label:
            second_new = new.replace("reference.legal_candidate", "reference.apply_move")
        else:
            raise RuntimeError(f"{label}: unexpected legal-candidate file")
        return text[:first] + new + text[first + len(old):second] + second_new + text[second + len(old):]
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one preimage, found {count}: {old[:100]!r}")
    return text.replace(old, new, 1)
'''
if source.count(old) != 1:
    raise RuntimeError("Could not verify the diagnostic script's replacement helper")
source = source.replace(old, new, 1)
exec(compile(source, "<stage52-foundation-diagnostics>", "exec"), {"__name__": "__main__"})
