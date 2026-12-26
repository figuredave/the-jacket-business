#!/usr/bin/env python3
"""ONEBOARD — the one production board across all your fronts.

Your production line runs the same stations on every front —
intake, build, verify, publish, vault — and this board reads
them all in one place, each front from its own production
ledger. One board, per-front rows: a pile on one front is
named on that front's row and never averaged into the system.

A unit stands at the last station its ledger records for it.
The pile on a front is the non-vault station holding the most
units; the board marks it so your eye goes where the work is
stuck. A front whose production ledger does not stand reads
UNMEASURED, with the missing record named — the board never
fills a gap in.

Verb:
  oneboard.py board [--config PATH]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontlib


def front_counts(cfg, front):
    """Return (counts, missing): units per station, from the
    front's own production ledger."""
    path = frontlib.ledger_path(cfg, front, "production")
    events, missing = frontlib.read_jsonl(path)
    if missing:
        return None, path
    last = {}
    for event in events:
        item = event.get("item")
        station = event.get("station")
        if item is not None and station in frontlib.STATIONS:
            last[item] = station
    counts = {station: 0 for station in frontlib.STATIONS}
    for station in last.values():
        counts[station] += 1
    return counts, None


def pile_of(counts):
    """The pile: the non-vault station holding the most units,
    or None when nothing is in flight."""
    best = None
    for station in frontlib.STATIONS[:-1]:
        if counts[station] and (best is None
                                or counts[station] > counts[best]):
            best = station
    return best


def board(cfg):
    lines = ["THE ONE BOARD — every front, every station"]
    for front in frontlib.fronts(cfg):
        counts, missing_path = front_counts(cfg, front)
        if counts is None:
            lines.append(
                f"{front.get('id')}: UNMEASURED — production "
                f"ledger does not stand ({missing_path})")
            continue
        pile = pile_of(counts)
        cells = " · ".join(f"{station} {counts[station]}"
                           for station in frontlib.STATIONS)
        line = f"{front.get('id')}: {cells}"
        if pile:
            line += f" · PILE >> {pile} ({counts[pile]} waiting)"
        lines.append(line)
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(prog="oneboard.py")
    parser.add_argument("--config", default="operator-config.json")
    sub = parser.add_subparsers(dest="verb", required=True)
    sub.add_parser("board")
    args = parser.parse_args(argv)
    cfg = frontlib.load_config(args.config)
    for line in board(cfg):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
