#!/usr/bin/env python3
"""MARKETING — the marketing understanding, as code.

Marketing is not a mood. On each of your fronts it is a
funnel, and this tool reads the funnel from the front's own
marketing ledger:

  reached -> engaged -> trailed home -> converted

Each stage is counted in distinct audience units (the "unit"
field on stage events), and the drop between stages prints
beside the counts — the funnel's shape, not a story about it.
"Converted" means whatever the front's own config declares
conversion to be on that front: a follow, a sale, a signup.
A front with no marketing ledger reads UNMEASURED and the
missing record is named; a stage with a standing ledger and
no events reads 0, which is a measurement, not a gap.

THE TRAIL-HOME READ: post events name the item; trail events
name the item whose trail brought the arrival ("via_item").
This tool counts arrivals per item, so the loop — word,
shipped, followed home — stands as a measurement: which of
your items actually move people home, and which shipped and
moved no one.

NEVER-TWICE FOR CAMPAIGNS: the same pitch pushed twice on
one front flags by name. Fresh material each round is the
law; a repeated pitch is a finding, not a strategy.

Stage event: {"kind": "reach"|"engage"|"trail"|"convert",
"unit": ..., "via_item": ... (trail events)}.
Post event: {"kind": "post", "item": ..., "pitch": ...,
"material": ..., "trail": ...}.

Verb:
  marketing.py funnel [--config PATH]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontlib

STAGES = [("reach", "reached"), ("engage", "engaged"),
          ("trail", "trailed home"), ("convert", "converted")]
KINDS = {kind for kind, _ in STAGES}


def funnel_of(events):
    """Distinct units per stage, in funnel order."""
    units = {kind: set() for kind, _ in STAGES}
    for event in events:
        kind = event.get("kind")
        if kind in KINDS:
            unit = event.get("unit")
            if unit is not None:
                units[kind].add(unit)
    return [(label, len(units[kind])) for kind, label in STAGES]


def trail_arrivals(events):
    """Arrivals per item, from trail events' via_item."""
    arrivals = {}
    for event in events:
        if event.get("kind") == "trail":
            via = event.get("via_item")
            if via is not None:
                arrivals[via] = arrivals.get(via, 0) + 1
    return arrivals


def repeated_pitches(events):
    seen = {}
    repeated = []
    for event in events:
        if event.get("kind") == "post":
            pitch = event.get("pitch")
            if pitch is None:
                continue
            if pitch in seen and pitch not in repeated:
                repeated.append(pitch)
            seen[pitch] = seen.get(pitch, 0) + 1
    return repeated


def report(cfg):
    lines = []
    for front in frontlib.fronts(cfg):
        fid = front.get("id")
        path = frontlib.ledger_path(cfg, front, "marketing")
        events, missing = frontlib.read_jsonl(path)
        if missing:
            lines.append(f"{fid}: UNMEASURED — marketing ledger "
                         f"does not stand ({path})")
            continue
        stages = funnel_of(events)
        shape = []
        prev = None
        for label, count in stages:
            if prev is None:
                shape.append(f"{label} {count}")
            else:
                shape.append(f"{label} {count} "
                             f"(drop {prev - count})")
            prev = count
        conversion = front.get("conversion") or "undeclared"
        lines.append(f"{fid}: FUNNEL " + " -> ".join(shape) +
                     f" · conversion here means: {conversion}")
        arrivals = trail_arrivals(events)
        posted = {e.get("item") for e in events
                  if e.get("kind") == "post"}
        for item in sorted(x for x in posted if x is not None):
            lines.append(f"{fid}: TRAIL-HOME item {item} — "
                         f"{arrivals.get(item, 0)} arrived home")
        for pitch in repeated_pitches(events):
            lines.append(f"{fid}: NEVER-TWICE — pitch "
                         f"'{pitch}' pushed more than once "
                         f"on this front")
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(prog="marketing.py")
    parser.add_argument("--config", default="operator-config.json")
    sub = parser.add_subparsers(dest="verb", required=True)
    sub.add_parser("funnel")
    args = parser.parse_args(argv)
    cfg = frontlib.load_config(args.config)
    for line in report(cfg):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
