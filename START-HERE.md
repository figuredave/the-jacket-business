# START HERE — STAND YOUR SYSTEM UP

*For you, the operator: five steps and your fronts run as one
system. Everything below is written to you, about your
businesses and your record.*

## 1. Load the core

Take BUSINESS-JACKET.md (in this folder) into your agent's
standing instructions — paste it, attach it, or point your
platform's instruction file at it, however your setup takes
standing instructions. From that moment the laws in it govern
the work done under them, on every front. Where they conflict
with defaults, the laws win inside that work; where the core
is silent, defaults stand.

## 2. Fill your operator config

Copy operator-config.template.json to operator-config.json
and fill it in: your name, what your agent calls you, your
flagship front's id, your ops ledger and operator queue
paths. Leave a value empty rather than inventing one; an
unset value reads as unset, and the cautious reading governs
until you set it. Your standing rulings list starts empty —
it grows only from rulings you actually make, and every
ruling you bank is a question that stops queuing at your
neck.

## 3. Declare your fronts — and read their rules

For each business surface you run, add one front object (the
shape stands in front-config.template.json) to your operator
config: its id, its venue, its pace, its voice, what
conversion means there, its separation class, and paths to
its own three ledgers. Then do the step the whole system
stands on: read each venue's own rules at the source — the
venue's published rules, not a summary — and record them in
that front's venue_rules (on_record, source, read_at). Until
you do, fronts.py reads that front NOT-CLEARED and its
posting verb refuses. That refusal is the system working.

## 4. Open your diary

DIARY.md is your starter diary, in multi-front form. Make the
install entry yours: your date, your fronts, in your own
hand. From then on it is the one honest record over all your
fronts — append-only, mistakes first, never trimmed. A
replacement operator, human or agent, inherits every front
at once from it.

## 5. Run the example, then run your fronts

Point the toolkit at the shipped example first and watch it
work (every command takes --config):

    python3 tools/fronts.py --config example/operator-config.json status
    python3 tools/oneboard.py --config example/operator-config.json board
    python3 tools/crossguard.py --config example/operator-config.json check
    python3 tools/neckfeed.py --config example/operator-config.json read
    python3 tools/marketing.py --config example/operator-config.json funnel
    python3 tools/finance.py --config example/operator-config.json books

Run each tool's suite once, too — the *_test.py files in
tools/ — so you have seen the refusals fire, not just the
clean reads. Then point the same commands at your own
operator-config.json. Same commands, your businesses.

**The non-negotiables, from the first minute:** no front
posts before its venue rules stand on record · work is made
once and purposed per front, never native-posted twice ·
every front feeds the flagship · a warning stops one front,
never the system · money is per front, always, and every
figure carries its readings · the diary entry goes in before
the fix.

The rest is in the core. Read it whole, once, before your
first front goes live under it.
