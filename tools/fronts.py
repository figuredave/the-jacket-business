#!/usr/bin/env python3
"""FRONTS — the front registry of the Business Edition.

Your businesses run as fronts of one system. This registry is
where each front is declared: its name, its venue, whether its
venue's rules stand on record, its pace and brake, its
separation class. The registry carries the venue-rules law as
code:

  A front whose venue rules are not on record reads
  NOT-CLEARED, and its posting verb refuses. No exceptions, no
  override flag — the fix is to read the venue's rules at the
  source and record them, not to argue with the gate.

Risk isolation stands here too: a front whose brake reads
"stopped" (a warning, a flag, a limit on that venue) refuses
its own posting verb and no other front's. One front's trouble
never contaminates the system.

Verbs:
  fronts.py status [--config PATH]
      Every front: id, venue, CLEARED / NOT-CLEARED, brake,
      separation class.
  fronts.py check <front-id> [--config PATH]
      One front's clearance, with its reason.
  fronts.py post <front-id> <item-id> [--config PATH]
      The clearance gate in front of any posting act. This
      tool carries the gate, not a platform client: CLEARED
      means the law lets the act proceed to your own posting
      route; REFUSED means it does not, and says why.

Exit codes: 0 = read / cleared · 2 = refused · 3 = not found.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontlib


def cmd_status(cfg):
    rows = frontlib.fronts(cfg)
    if not rows:
        print("FRONTS: none declared in this config")
        return 0
    for front in rows:
        state, reason = frontlib.clearance(front)
        brake = front.get("pace", {}).get("brake", "clear")
        print(f"{front.get('id')} · venue {front.get('venue')} · "
              f"{state} ({reason}) · brake {brake} · "
              f"separation {front.get('separation', 'open')}")
    return 0


def cmd_check(cfg, front_id):
    front = frontlib.get_front(cfg, front_id)
    if front is None:
        print(f"NOT FOUND: no front with id {front_id}")
        return 3
    state, reason = frontlib.clearance(front)
    print(f"{front_id}: {state} — {reason}")
    return 0 if state == "CLEARED" else 2


def cmd_post(cfg, front_id, item_id):
    front = frontlib.get_front(cfg, front_id)
    if front is None:
        print(f"NOT FOUND: no front with id {front_id}")
        return 3
    state, reason = frontlib.clearance(front)
    if state != "CLEARED":
        print(f"REFUSED: {front_id} is NOT-CLEARED — {reason}. "
              f"Item {item_id} does not post.")
        return 2
    brake = front.get("pace", {}).get("brake", "clear")
    if brake == "stopped":
        print(f"REFUSED: {front_id} is STOPPED — a warning on "
              f"this front stops this front only. Item {item_id} "
              f"does not post; your other fronts are untouched.")
        return 2
    print(f"CLEARED TO POST: {item_id} on {front_id} "
          f"(brake {brake}) — proceed by your own posting route.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="fronts.py")
    parser.add_argument("--config", default="operator-config.json")
    sub = parser.add_subparsers(dest="verb", required=True)
    sub.add_parser("status")
    p_check = sub.add_parser("check")
    p_check.add_argument("front_id")
    p_post = sub.add_parser("post")
    p_post.add_argument("front_id")
    p_post.add_argument("item_id")
    args = parser.parse_args(argv)
    cfg = frontlib.load_config(args.config)
    if args.verb == "status":
        return cmd_status(cfg)
    if args.verb == "check":
        return cmd_check(cfg, args.front_id)
    if args.verb == "post":
        return cmd_post(cfg, args.front_id, args.item_id)
    return 0


if __name__ == "__main__":
    sys.exit(main())
