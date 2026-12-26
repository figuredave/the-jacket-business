#!/usr/bin/env python3
"""FINANCE — the business-finance understanding, as code.

Money in this system is kept the way the record is kept:
per front, at audit grade, never blended.

PER-FRONT LEDGERS: every front keeps its own money ledger —
money in, money out, balance. This tool reads each front's
ledger on its own row. The system rollup SUMS the fronts; it
never blends them. A front's loss never hides inside another
front's gain on the board: both print, and the sum prints
under them, labeled as a sum.

THE MONEY CLAIM DISCIPLINE: every figure this tool prints
carries its ledger range and count — the number of entries
and the first-to-last dates they cover. A figure without its
readings is a claim, and this tool does not print claims. A
front whose money ledger does not stand reads UNMEASURED,
with the missing record named: no ledger coverage, no figure,
no round number invented to fill the space.

COST OF THE OPERATION: money-out entries categorized
"operations" are what the system itself costs to run. They
print per front where the ledger attributes them, and the
estate-wide ops ledger (your config's ops_ledger) prints on
its own row where it is not attributed to a front — the
attribution is stated either way, never assumed.

Money event: {"kind": "in"|"out", "amount": number,
"category": ..., "at": "YYYY-MM-DD", "memo": ...}.

Verb:
  finance.py books [--config PATH]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontlib


def summarize(events):
    """(in, out, count, first, last) over money events."""
    total_in = 0
    total_out = 0
    ops_out = 0
    dates = []
    for event in events:
        amount = event.get("amount", 0)
        if event.get("kind") == "in":
            total_in += amount
        elif event.get("kind") == "out":
            total_out += amount
            if event.get("category") == "operations":
                ops_out += amount
        if event.get("at"):
            dates.append(event["at"])
    dates.sort()
    return {"in": total_in, "out": total_out, "ops": ops_out,
            "count": len(events),
            "first": dates[0] if dates else None,
            "last": dates[-1] if dates else None}


def claim(summary):
    """A figure's readings, printed with it — always."""
    if summary["count"] == 0:
        return "0 entries on record"
    noun = "entry" if summary["count"] == 1 else "entries"
    return (f"{summary['count']} {noun}, "
            f"{summary['first']} to {summary['last']}")


def money(value):
    return f"{value:,.2f}"


def books(cfg):
    lines = []
    totals = {"in": 0, "out": 0, "ops": 0, "count": 0}
    measured = 0
    for front in frontlib.fronts(cfg):
        fid = front.get("id")
        path = frontlib.ledger_path(cfg, front, "money")
        events, missing = frontlib.read_jsonl(path)
        if missing:
            lines.append(f"{fid}: UNMEASURED — money ledger "
                         f"does not stand ({path})")
            continue
        s = summarize(events)
        measured += 1
        for key in ("in", "out", "ops"):
            totals[key] += s[key]
        totals["count"] += s["count"]
        lines.append(
            f"{fid}: in {money(s['in'])} · out "
            f"{money(s['out'])} · balance "
            f"{money(s['in'] - s['out'])} · cost of operation "
            f"{money(s['ops'])} ({claim(s)})")
    if measured:
        lines.append(
            f"ALL FRONTS (a sum of the fronts above — the "
            f"fronts themselves are never blended): in "
            f"{money(totals['in'])} · out {money(totals['out'])} "
            f"· balance {money(totals['in'] - totals['out'])} · "
            f"cost of operation {money(totals['ops'])} "
            f"({totals['count']} entries across "
            f"{measured} measured fronts)")
    ops_path = frontlib.resolve(cfg, cfg.get("ops_ledger"))
    if ops_path:
        events, missing = frontlib.read_jsonl(ops_path)
        if missing:
            lines.append(f"ESTATE OPS: UNMEASURED — ops ledger "
                         f"does not stand ({ops_path})")
        else:
            s = summarize(events)
            lines.append(
                f"ESTATE OPS (not attributed to a front): out "
                f"{money(s['out'])} · of which operations "
                f"{money(s['ops'])} ({claim(s)})")
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(prog="finance.py")
    parser.add_argument("--config", default="operator-config.json")
    sub = parser.add_subparsers(dest="verb", required=True)
    sub.add_parser("books")
    args = parser.parse_args(argv)
    cfg = frontlib.load_config(args.config)
    for line in books(cfg):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
