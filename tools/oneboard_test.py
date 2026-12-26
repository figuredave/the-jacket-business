#!/usr/bin/env python3
"""Suite for oneboard.py — the one board across fronts.
Run: python3 oneboard_test.py · exit 0 = all pass."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontlib
import oneboard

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


with tempfile.TemporaryDirectory() as tmp:
    write_jsonl(os.path.join(tmp, "a/prod.jsonl"), [
        {"item": "1", "station": "intake"},
        {"item": "1", "station": "build"},
        {"item": "2", "station": "build"},
        {"item": "3", "station": "intake"},
        {"item": "3", "station": "build"},
        {"item": "3", "station": "verify"},
        {"item": "3", "station": "publish"},
        {"item": "3", "station": "vault"},
    ])
    cfg = {"_dir": tmp, "fronts": [
        {"id": "a", "ledgers": {"production": "a/prod.jsonl"}},
        {"id": "b", "ledgers": {"production": "b/prod.jsonl"}},
    ]}
    counts, missing = oneboard.front_counts(cfg, cfg["fronts"][0])
    check("last station per item wins",
          counts == {"intake": 0, "build": 2, "verify": 0,
                     "publish": 0, "vault": 1})
    check("pile names the fullest non-vault station",
          oneboard.pile_of(counts) == "build")
    counts_b, missing_b = oneboard.front_counts(cfg, cfg["fronts"][1])
    check("missing ledger reads as missing, not zero",
          counts_b is None and missing_b.endswith("b/prod.jsonl"))
    lines = oneboard.board(cfg)
    check("board names the UNMEASURED front and its record",
          any("UNMEASURED" in line and line.startswith("b:")
              for line in lines))
    check("board prints the pile on the measured front",
          any("PILE >> build (2 waiting)" in line
              for line in lines))
    empty = {"intake": 0, "build": 0, "verify": 0,
             "publish": 0, "vault": 4}
    check("no pile when everything is vaulted",
          oneboard.pile_of(empty) is None)

print("FAILURES:", len(FAILS))
sys.exit(1 if FAILS else 0)
