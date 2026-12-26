#!/usr/bin/env python3
"""Suite for finance.py — per-front books, the unblended
rollup, and the money claim discipline.
Run: python3 finance_test.py · exit 0 = all pass."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finance

FAILS = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        FAILS.append(name)


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")


EVENTS = [
    {"kind": "in", "amount": 100, "category": "sales",
     "at": "2026-12-01"},
    {"kind": "out", "amount": 30, "category": "operations",
     "at": "2026-12-03"},
    {"kind": "out", "amount": 10, "category": "supplies",
     "at": "2026-12-02"},
]
s = finance.summarize(EVENTS)
check("summary sums in, out, and operations cost",
      s["in"] == 100 and s["out"] == 40 and s["ops"] == 30)
check("every figure carries its range and count",
      finance.claim(s) == "3 entries, 2026-12-01 to 2026-12-03")

with tempfile.TemporaryDirectory() as tmp:
    write_jsonl(os.path.join(tmp, "win/money.jsonl"), [
        {"kind": "in", "amount": 500, "category": "sales",
         "at": "2026-12-01"}])
    write_jsonl(os.path.join(tmp, "loss/money.jsonl"), [
        {"kind": "out", "amount": 200, "category": "operations",
         "at": "2026-12-02"}])
    cfg = {"_dir": tmp, "ops_ledger": None, "fronts": [
        {"id": "win", "ledgers": {"money": "win/money.jsonl"}},
        {"id": "loss", "ledgers": {"money": "loss/money.jsonl"}},
        {"id": "ghost", "ledgers": {"money": "ghost/money.jsonl"}},
    ]}
    lines = finance.books(cfg)
    check("a losing front prints its own loss, unhidden",
          any(line.startswith("loss:") and "balance -200.00"
              in line for line in lines))
    check("the rollup sums without blending the fronts away",
          any(line.startswith("ALL FRONTS") and "balance 300.00"
              in line and "never blended" in line
              for line in lines))
    check("a front with no ledger reads UNMEASURED",
          any(line.startswith("ghost:") and "UNMEASURED" in line
              for line in lines))

print("FAILURES:", len(FAILS))
sys.exit(1 if FAILS else 0)
