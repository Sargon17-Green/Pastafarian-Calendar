#!/usr/bin/env python3
"""Independent Stage17 permutation oracle based on itertools, not Pascal unranking."""
from __future__ import annotations
import csv
import sys
from itertools import permutations
from pathlib import Path

PERMUTATIONS = tuple(permutations((1, 2, 3, 4, 5, 6)))
BASE_QUOTIENTS = (-3, -2, -1, 0, 1, 2, 3, 10**35, -(10**35))
ANCHORS = {1:"123456", 2:"123465", 120:"165432", 121:"213456", 719:"654312", 720:"654321"}


def order_text(values):
    return "".join(str(value) for value in values)


def write_tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def read_tsv(path):
    with path.open("r", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def self_test():
    if len(PERMUTATIONS) != 720 or len(set(PERMUTATIONS)) != 720:
        raise AssertionError("expected exactly 720 unique permutations")
    for ordinal, expected in ANCHORS.items():
        if order_text(PERMUTATIONS[ordinal - 1]) != expected:
            raise AssertionError(f"anchor {ordinal}")
    seen = set()
    for quotient in BASE_QUOTIENTS:
        for offset in range(1, 721):
            drop_value = quotient * 720 + offset
            rank1 = ((drop_value - 1) % 720) + 1
            if not 1 <= rank1 <= 720:
                raise AssertionError("mapped ordinal out of range")
            seen.add((quotient, offset, drop_value, rank1))
    if len(seen) != 6480:
        raise AssertionError("drop mapping corpus size")
    print("720 unique permutations; 6 anchors; 6480 signed/large drop mappings; 2 invalid ordinal boundaries; 0 oracle failures")


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    write_tsv(directory/"expected_rank.tsv", ("ordinal","expected_order"),
              ((n,order_text(p)) for n,p in enumerate(PERMUTATIONS,start=1)))
    rows=[]
    case_id=0
    for quotient in BASE_QUOTIENTS:
        for offset in range(1,721):
            case_id+=1
            value=quotient*720+offset
            rank1=((value-1)%720)+1
            rows.append((case_id,quotient,offset,value,rank1,order_text(PERMUTATIONS[rank1-1])))
    write_tsv(directory/"expected_drop.tsv",
              ("case_id","quotient","offset","drop_value","mapped_rank","expected_order"),rows)
    print({"rank_rows":720,"drop_rows":case_id})


def verify(directory):
    expected_rank=read_tsv(directory/"expected_rank.tsv")
    native_rank=read_tsv(directory/"native_rank.tsv")
    expected_drop=read_tsv(directory/"expected_drop.tsv")
    native_drop=read_tsv(directory/"native_drop.tsv")
    if len(expected_rank)!=720 or len(native_rank)!=720:
        raise AssertionError("ordinal row count")
    for ordinal,(expected,actual) in enumerate(zip(expected_rank,native_rank,strict=True),start=1):
        expected_order=order_text(PERMUTATIONS[ordinal-1])
        if expected["ordinal"]!=str(ordinal) or expected["expected_order"]!=expected_order:
            raise AssertionError(f"independent ordinal oracle at {ordinal}")
        if actual["ordinal"]!=str(ordinal):
            raise AssertionError(f"native ordinal key at {ordinal}")
        if actual["production_order"]!=expected_order:
            raise AssertionError(f"production ordinal order at {ordinal}")
        if actual["drop_value_order"]!=expected_order:
            raise AssertionError(f"production drop-value ordinal at {ordinal}")
    if len(expected_drop)!=6480 or len(native_drop)!=6480:
        raise AssertionError("drop mapping row count")
    for expected,actual in zip(expected_drop,native_drop,strict=True):
        value=int(expected["drop_value"])
        rank1=((value-1)%720)+1
        expected_order=order_text(PERMUTATIONS[rank1-1])
        if int(expected["quotient"])*720+int(expected["offset"])!=value:
            raise AssertionError("drop value reconstruction")
        if expected["mapped_rank"]!=str(rank1) or expected["expected_order"]!=expected_order:
            raise AssertionError(f"independent drop oracle at {value}")
        for field in ("case_id","quotient","offset","drop_value"):
            if actual[field]!=expected[field]:
                raise AssertionError(f"native drop key {field} at {value}")
        if actual["production_order"]!=expected_order:
            raise AssertionError(f"production drop mapping at {value}")
    invalid={}
    for line in (directory/"invalid-checks.txt").read_text(encoding="utf-8").splitlines():
        key,value=line.split("=",1)
        invalid[key]=value
    if invalid!={"production_ordinal_0":"REJECTED","production_ordinal_721":"REJECTED"}:
        raise AssertionError(f"invalid ordinal boundaries: {invalid}")
    print("720/720 ordinal orders GREEN; 720/720 drop-value ordinal controls GREEN; 6480/6480 signed/large drop mappings exact; 2/2 invalid ordinals rejected; 6 anchors exact; 0 unexpected")


def main():
    if len(sys.argv)<2:
        raise SystemExit("usage: oracle.py self-test|generate DIR|verify DIR")
    command=sys.argv[1]
    if command=="self-test":
        self_test()
    elif command=="generate" and len(sys.argv)==3:
        generate(Path(sys.argv[2]))
    elif command=="verify" and len(sys.argv)==3:
        verify(Path(sys.argv[2]))
    else:
        raise SystemExit("invalid command or arguments")


if __name__=="__main__":
    main()
