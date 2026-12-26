#!/usr/bin/env python3
"""Suite for crossguard.py — the cross-front laws.
Run: python3 crossguard_test.py · exit 0 = all pass."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crossguard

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


def make_cfg(tmp, home_posts, away_posts, separation="real-only"):
    write_jsonl(os.path.join(tmp, "home/m.jsonl"), home_posts)
    write_jsonl(os.path.join(tmp, "away/m.jsonl"), away_posts)
    return {"_dir": tmp, "flagship": "home", "fronts": [
        {"id": "home", "separation": "open", "flagship": True,
         "ledgers": {"marketing": "home/m.jsonl"}},
        {"id": "away", "separation": separation, "flagship": False,
         "ledgers": {"marketing": "away/m.jsonl"}},
    ]}


with tempfile.TemporaryDirectory() as tmp:
    clean_home = [{"kind": "post", "item": "H1", "pitch": "p1",
                   "material": "real"}]
    clean_away = [{"kind": "post", "item": "A1", "pitch": "p2",
                   "material": "real", "trail": "home"}]
    flags, refusals, _ = crossguard.check(
        make_cfg(tmp, clean_home, clean_away))
    check("clean fronts pass clean", not flags and not refusals)

    dup_away = [{"kind": "post", "item": "H1", "pitch": "p2",
                 "material": "real", "trail": "home"}]
    flags, _, _ = crossguard.check(
        make_cfg(tmp, clean_home, dup_away))
    check("same item on two fronts flags NEVER-TWICE-ACROSS-FRONTS",
          any(f.startswith("NEVER-TWICE-ACROSS-FRONTS")
              for f in flags))

    no_trail = [{"kind": "post", "item": "A1", "pitch": "p2",
                 "material": "real"}]
    flags, _, _ = crossguard.check(
        make_cfg(tmp, clean_home, no_trail))
    check("post without trail home flags TRAIL-MISSING",
          any(f.startswith("TRAIL-MISSING") for f in flags))

    made = [{"kind": "post", "item": "A1", "pitch": "p2",
             "material": "made", "trail": "home"}]
    _, refusals, _ = crossguard.check(
        make_cfg(tmp, clean_home, made))
    check("made material on a real-only front is REFUSED",
          any(r.startswith("SEPARATION-REFUSED") for r in refusals))
    _, refusals_open, _ = crossguard.check(
        make_cfg(tmp, clean_home, made, separation="open"))
    check("the same post on an open front is not refused",
          not refusals_open)

print("FAILURES:", len(FAILS))
sys.exit(1 if FAILS else 0)
