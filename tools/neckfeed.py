#!/usr/bin/env python3
"""NECKFEED — the operator-neck read.

You are the one neck every front shares: every question,
approval, and ruling that reaches you has passed through a
hole exactly one person wide. This read keeps that hole from
becoming the pile-up. It reads everything queued for you
across all fronts and splits the queue by the standing-rulings
test:

  CANDIDATE-COVERED — the item's words match a standing ruling
  you have already made (its covers list, in your operator
  config). A word-match is a candidate for your check, never
  settled proof: the item can likely be answered from the
  ruling instead of queuing at your neck, and the match is
  printed so you — or your agent, under your rules — can
  confirm it cheaply.

  BARE — nothing in your standing rulings matches. This is
  the queue that is truly yours: it is printed by name, front
  by front, because nobody else can move it.

The feed narrows in code, not by hope: rulings you bank widen
what the covered side catches, and the bare side is always
the honest remainder.

Queue event: {"front": ..., "item": ..., "question": ...,
"topic": ..., "at": ...} in the operator queue ledger your
config names.

Verb:
  neckfeed.py read [--config PATH]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontlib


def match_ruling(rulings, text):
    """The first standing ruling whose covers list matches the
    text, or None. A match is a candidate, never proof."""
    low = (text or "").lower()
    for ruling in rulings:
        for cover in ruling.get("covers", []):
            if cover.lower() in low:
                return ruling
    return None


def read(cfg):
    path = frontlib.resolve(cfg, cfg.get("operator_queue"))
    events, missing = frontlib.read_jsonl(path)
    if missing:
        return None, path
    rulings = cfg.get("standing_rulings", [])
    covered = []
    bare = []
    for event in events:
        text = f"{event.get('topic', '')} {event.get('question', '')}"
        ruling = match_ruling(rulings, text)
        if ruling:
            covered.append((event, ruling.get("id")))
        else:
            bare.append(event)
    return (covered, bare), None


def main(argv=None):
    parser = argparse.ArgumentParser(prog="neckfeed.py")
    parser.add_argument("--config", default="operator-config.json")
    sub = parser.add_subparsers(dest="verb", required=True)
    sub.add_parser("read")
    args = parser.parse_args(argv)
    cfg = frontlib.load_config(args.config)
    result, missing_path = read(cfg)
    if result is None:
        print(f"NECK FEED: UNMEASURED — operator queue does not "
              f"stand ({missing_path})")
        return 0
    covered, bare = result
    for event, ruling_id in covered:
        print(f"CANDIDATE-COVERED: [{event.get('front')}] "
              f"{event.get('item')} — matches standing ruling "
              f"{ruling_id} (a candidate: confirm before it "
              f"leaves your queue)")
    for event in bare:
        print(f"BARE: [{event.get('front')}] {event.get('item')} "
              f"— {event.get('question')}")
    print(f"NECK FEED: {len(covered) + len(bare)} queued · "
          f"{len(covered)} candidate-covered · {len(bare)} bare")
    return 0


if __name__ == "__main__":
    sys.exit(main())
