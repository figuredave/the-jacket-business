#!/usr/bin/env python3
"""Suite for fronts.py — the registry and its clearance gate.
Run: python3 fronts_test.py · exit 0 = all pass."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontlib
import fronts

FAILS = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        FAILS.append(name)


def write_cfg(tmp, front_list):
    cfg = {"format": "jacket-business-operator-config/1",
           "operator": {"name": "Test"}, "flagship": "a",
           "standing_rulings": [], "ops_ledger": None,
           "operator_queue": "queue.jsonl", "fronts": front_list}
    path = os.path.join(tmp, "operator-config.json")
    with open(path, "w") as fh:
        json.dump(cfg, fh)
    return frontlib.load_config(path)


def front(fid, on_record=True, brake="clear"):
    return {"id": fid, "name": fid, "venue": "venue",
            "venue_rules": {"on_record": on_record},
            "pace": {"cadence": "weekly", "brake": brake},
            "separation": "open", "flagship": fid == "a",
            "ledgers": {}}


with tempfile.TemporaryDirectory() as tmp:
    cfg = write_cfg(tmp, [front("a"), front("b", on_record=False)])
    check("cleared front reads CLEARED",
          fronts.cmd_check(cfg, "a") == 0)
    check("rules-not-on-record front is refused at check",
          fronts.cmd_check(cfg, "b") == 2)
    check("post on a cleared front is allowed",
          fronts.cmd_post(cfg, "a", "X1") == 0)
    check("post on a NOT-CLEARED front is refused",
          fronts.cmd_post(cfg, "b", "X1") == 2)
    check("unknown front is not found",
          fronts.cmd_post(cfg, "nope", "X1") == 3)

    cfg2 = write_cfg(tmp, [front("a", brake="stopped"), front("b")])
    check("stopped front refuses its own post",
          fronts.cmd_post(cfg2, "a", "X1") == 2)
    check("isolation: the stopped front does not block another",
          fronts.cmd_post(cfg2, "b", "X1") == 0)

    state, reason = frontlib.clearance(front("z", on_record=False))
    check("clearance names the reason",
          state == "NOT-CLEARED" and "not on record" in reason)

print("FAILURES:", len(FAILS))
sys.exit(1 if FAILS else 0)
