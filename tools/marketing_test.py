#!/usr/bin/env python3
"""Suite for marketing.py — the funnel, the trail-home read,
and never-twice for campaigns.
Run: python3 marketing_test.py · exit 0 = all pass."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marketing

FAILS = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        FAILS.append(name)


EVENTS = [
    {"kind": "reach", "unit": "u1"}, {"kind": "reach", "unit": "u2"},
    {"kind": "reach", "unit": "u3"}, {"kind": "reach", "unit": "u3"},
    {"kind": "engage", "unit": "u1"}, {"kind": "engage", "unit": "u2"},
    {"kind": "trail", "unit": "u1", "via_item": "X"},
    {"kind": "convert", "unit": "u1"},
    {"kind": "post", "item": "X", "pitch": "launch"},
    {"kind": "post", "item": "Y", "pitch": "launch"},
]

check("funnel counts distinct units per stage",
      marketing.funnel_of(EVENTS) == [("reached", 3), ("engaged", 2),
                                      ("trailed home", 1),
                                      ("converted", 1)])
check("trail arrivals count per item",
      marketing.trail_arrivals(EVENTS) == {"X": 1})
check("a pitch pushed twice on one front is named",
      marketing.repeated_pitches(EVENTS) == ["launch"])

with tempfile.TemporaryDirectory() as tmp:
    cfg = {"_dir": tmp, "fronts": [
        {"id": "ghost", "conversion": "a follow",
         "ledgers": {"marketing": "ghost/m.jsonl"}}]}
    lines = marketing.report(cfg)
    check("a front with no ledger reads UNMEASURED, record named",
          any("UNMEASURED" in line and "ghost/m.jsonl" in line
              for line in lines))

print("FAILURES:", len(FAILS))
sys.exit(1 if FAILS else 0)
