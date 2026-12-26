#!/usr/bin/env python3
"""CROSSGUARD — the cross-front laws, as checks.

One system, many fronts — and three laws govern what may move
between them. This guard reads every front's marketing ledger
(the post events stand there) and checks all three:

  NEVER-TWICE-ACROSS-FRONTS — the same item native-posted on
  two fronts. Work is made once and purposed per front;
  cross-sharing travels by a front's own share route, never by
  a second native post of the same item.

  TRAIL-MISSING — a post on a non-flagship front whose trail
  pointer does not name the flagship. Every front feeds the
  flagship; a post without its trail home is a post that
  strands its audience.

  SEPARATION-REFUSED — made material carried on a front whose
  separation class is real-only. Real and made never mix on a
  real-only front; this class refuses, it does not flag.

A post event: {"kind": "post", "item": ..., "pitch": ...,
"material": "real" | "made", "trail": "<flagship front id>"}.
The flagship's own posts need no trail pointer — they stand
at home already.

Verb:
  crossguard.py check [--config PATH]
Exit 0 = clean or flags only · 2 = a refusal stands.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontlib


def posts_by_front(cfg):
    """front id -> (post events, missing path or None)."""
    out = {}
    for front in frontlib.fronts(cfg):
        path = frontlib.ledger_path(cfg, front, "marketing")
        events, missing = frontlib.read_jsonl(path)
        if missing:
            out[front.get("id")] = (None, path)
        else:
            out[front.get("id")] = (
                [e for e in events if e.get("kind") == "post"], None)
    return out


def check(cfg):
    flagship = frontlib.flagship_id(cfg)
    by_front = posts_by_front(cfg)
    flags = []
    refusals = []
    notes = []
    posted_on = {}
    for front in frontlib.fronts(cfg):
        fid = front.get("id")
        posts, missing_path = by_front[fid]
        if posts is None:
            notes.append(f"{fid}: UNMEASURED — marketing ledger "
                         f"does not stand ({missing_path})")
            continue
        for post in posts:
            item = post.get("item")
            posted_on.setdefault(item, set()).add(fid)
            if fid != flagship:
                if post.get("trail") != flagship:
                    flags.append(
                        f"TRAIL-MISSING: item {item} on {fid} "
                        f"carries no trail home to {flagship}")
            if (front.get("separation") == "real-only"
                    and post.get("material") == "made"):
                refusals.append(
                    f"SEPARATION-REFUSED: item {item} is made "
                    f"material on {fid}, a real-only front")
    for item, where in sorted(posted_on.items()):
        if len(where) > 1:
            flags.append(
                f"NEVER-TWICE-ACROSS-FRONTS: item {item} "
                f"native-posted on {', '.join(sorted(where))}")
    return flags, refusals, notes


def main(argv=None):
    parser = argparse.ArgumentParser(prog="crossguard.py")
    parser.add_argument("--config", default="operator-config.json")
    sub = parser.add_subparsers(dest="verb", required=True)
    sub.add_parser("check")
    args = parser.parse_args(argv)
    cfg = frontlib.load_config(args.config)
    flags, refusals, notes = check(cfg)
    for note in notes:
        print(note)
    for flag in flags:
        print(flag)
    for refusal in refusals:
        print(refusal)
    print(f"CROSSGUARD: {len(flags)} flagged · "
          f"{len(refusals)} refused")
    return 2 if refusals else 0


if __name__ == "__main__":
    sys.exit(main())
