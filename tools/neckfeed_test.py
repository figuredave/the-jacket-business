#!/usr/bin/env python3
"""Suite for neckfeed.py — the operator-neck read.
Run: python3 neckfeed_test.py · exit 0 = all pass."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neckfeed

FAILS = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        FAILS.append(name)


RULINGS = [{"id": "SR-1", "covers": ["pricing"],
            "ruling": "answer from the price list"}]

check("a ruling matches its covered words",
      neckfeed.match_ruling(RULINGS, "Pricing for spring?")["id"]
      == "SR-1")
check("uncovered text matches nothing",
      neckfeed.match_ruling(RULINGS, "open a new front?") is None)

with tempfile.TemporaryDirectory() as tmp:
    queue = os.path.join(tmp, "queue.jsonl")
    with open(queue, "w") as fh:
        fh.write(json.dumps(
            {"front": "a", "item": "Q1", "topic": "pricing",
             "question": "what is the pricing?"}) + "\n")
        fh.write(json.dumps(
            {"front": "b", "item": "Q2", "topic": "expansion",
             "question": "open a third front?"}) + "\n")
    cfg = {"_dir": tmp, "operator_queue": "queue.jsonl",
           "standing_rulings": RULINGS, "fronts": []}
    (covered, bare), missing = neckfeed.read(cfg)
    check("queue splits covered from bare",
          len(covered) == 1 and len(bare) == 1
          and covered[0][1] == "SR-1" and bare[0]["item"] == "Q2")
    cfg2 = {"_dir": tmp, "operator_queue": "nope.jsonl",
            "standing_rulings": RULINGS, "fronts": []}
    result, missing_path = neckfeed.read(cfg2)
    check("missing queue reads UNMEASURED with its path",
          result is None and missing_path.endswith("nope.jsonl"))

print("FAILURES:", len(FAILS))
sys.exit(1 if FAILS else 0)
