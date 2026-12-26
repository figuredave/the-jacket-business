#!/usr/bin/env python3
"""FRONTLIB — the shared spine of the Business Edition toolkit.

Every tool in this kit reads the same operator config and the
same ledger forms through this module, so a front means the
same thing to the registry, the board, the guards, and the
money read. Stdlib only. Wearer-general: this file carries no
operator's specifics — the config carries the life.

THE FORMS (all JSON / JSONL, one event per line in ledgers):
  operator config  {"format": "jacket-business-operator-config/1",
                    "operator": {...}, "flagship": "<front id>",
                    "standing_rulings": [...], "ops_ledger": path|null,
                    "operator_queue": path, "fronts": [front, ...]}
  front            {"id", "name", "venue",
                    "venue_rules": {"on_record": bool,
                                    "source": ..., "read_at": ...},
                    "pace": {"cadence": ..., "brake": clear|warned|stopped},
                    "separation": "open" | "real-only",
                    "flagship": bool, "voice": ...,
                    "conversion": "what counts as converted here",
                    "ledgers": {"production": path, "marketing": path,
                                "money": path}}
  Ledger paths are relative to the config file's folder.
  A ledger file that does not stand reads as MISSING, and the
  tools print UNMEASURED for it — a missing record is named,
  never filled in.
"""
import json
import os

STATIONS = ["intake", "build", "verify", "publish", "vault"]


def load_config(path):
    """Load an operator config; remember its folder so ledger
    paths resolve against it."""
    path = os.path.abspath(path)
    with open(path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    cfg["_config_path"] = path
    cfg["_dir"] = os.path.dirname(path)
    return cfg


def fronts(cfg):
    return cfg.get("fronts", [])


def get_front(cfg, front_id):
    for front in fronts(cfg):
        if front.get("id") == front_id:
            return front
    return None


def flagship_id(cfg):
    if cfg.get("flagship"):
        return cfg["flagship"]
    for front in fronts(cfg):
        if front.get("flagship"):
            return front.get("id")
    return None


def resolve(cfg, path):
    if path is None:
        return None
    if os.path.isabs(path):
        return path
    return os.path.join(cfg["_dir"], path)


def ledger_path(cfg, front, kind):
    ledgers = front.get("ledgers", {})
    return resolve(cfg, ledgers.get(kind))


def read_jsonl(path):
    """Return (events, missing). A file that does not stand is
    (None, True): the caller prints UNMEASURED and names it."""
    if path is None or not os.path.exists(path):
        return None, True
    events = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if line:
                events.append(json.loads(line))
    return events, False


def front_cleared(front):
    """The venue-rules law as a reading: a front is CLEARED
    only when its venue's rules stand on record."""
    rules = front.get("venue_rules", {})
    return bool(rules.get("on_record"))


def clearance(front):
    """Return (state, reason): CLEARED, or NOT-CLEARED with the
    reason stated."""
    if front_cleared(front):
        return "CLEARED", "venue rules on record"
    return "NOT-CLEARED", "venue rules not on record"
