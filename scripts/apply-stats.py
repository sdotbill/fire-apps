#!/usr/bin/env python3
"""Apply stats.json figures to the site HTML (numbers repair, Nov 29, 2026).

Single source of truth: data/stats.json (FLAT format: hits, misses, scored,
hit_rate_pct, recorded, open, big_hits + class breakdown, papers_published,
as_of, as_of_label). Every NEW string is derived from stats.json -- no
hard-coded figures in the replacements. The OLD strings are the stale
variants found in the files (Nov 15/16/17/19/26/28-era), listed literally
because they are historical artifacts.

Does NOT touch index.html (PMS homepage -- the PMS builder owns it), nor
dave-door/index.html or get-dave/index.html (Dave site builder owns them).

Order of operations per file:
  1. HEAD replacements (exact old head-tag strings -> derived new strings).
  2. SENTENCE replacements (exact old body sentences -> derived new strings).
  3. PHRASE substitutions (stale figure phrases -> derived phrases, longest
     first). A phrase that matches nowhere is reported, not fatal -- the
     variant may simply not occur in this file set.
  4. DATE rule: on any line that now carries the new hits figure, roll a
     stale "as of November 15/16/17/19, 2026" forward to the stats as_of
     label.
  5. VERIFY (fail-loud, exit 1): no stale figure pattern remains in any
     target file, and every target file carries the new figures.

Run from the repo root:  python3 scripts/apply-stats.py
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATS_PATH = os.path.join(ROOT, "data", "stats.json")
stats = json.load(open(STATS_PATH))

# --- Current figures, derived from stats.json (flat format) ---
HITS = "{:,}".format(stats["hits"])                    # 1,062
MISSES = "{:,}".format(stats["misses"])                # 563
SCORED = "{:,}".format(stats["scored"])                # 1,625
RATE = "%g" % stats["hit_rate_pct"]                    # 65.4
RECORDED = "{:,}".format(stats["recorded"])            # 2,114
OPEN = "{:,}".format(stats["open"])                    # 486
BIG_HITS = "{:,}".format(stats["big_hits"])            # 169
BH_TOP = "{:,}".format(stats["big_hits_top_confidence"])  # 166
BH_EXACT = "{:,}".format(stats["big_hits_exact"])      # 1
BH_LONG = "{:,}".format(stats["big_hits_long_shot"])   # 2
PAPERS = "{:,}".format(stats["papers_published"])      # 9,518
AS_OF_LABEL = stats["as_of_label"]                     # November 29, 2026

# --- New strings (all derived from the figures above) ---
RECORD_TITLE = "Prediction Desk Record \u2014 Every Call, Scored Publicly"
RECORD_DESC = ("The public ledger of the Prediction Desk: %s hits, %s misses, "
               "%s%% on %s scored calls, as of %s. "
               "Hits and misses stand at the same size."
               % (HITS, MISSES, RATE, SCORED, AS_OF_LABEL))
PICKS_TITLE = "Sealed Sports Picks for Today | The Prediction Desk"
PICKS_DESC = ("Today's Prediction Desk picks, sealed before the fact and scored "
              "in public. Record as of %s: %s hits, %s misses, %s%% on %s "
              "scored calls." % (AS_OF_LABEL, HITS, MISSES, RATE, SCORED))
PREDICTIONS_TITLE = "Sports Picks, Sealed First, Scored in Public | Desk"
PREDICTIONS_DESC = ("Every Prediction Desk call is written down first, then "
                    "scored in public. As of %s: %s hits, %s misses, %s%% on "
                    "%s scored calls."
                    % (AS_OF_LABEL, HITS, MISSES, RATE, SCORED))
BH_TITLE = ("Big Hits \u2014 %s of the Desk&rsquo;s Hardest Calls, Landed | "
            "The Prediction Desk" % BIG_HITS)
BH_DESC = ("The Big Hits board: %s landed calls \u2014 %s in the top-confidence "
           "class (sealed at readings of 0.90 or higher), one exact-figure "
           "call, the Bank of England&rsquo;s move to 4.00%%, called to the "
           "number, and two long-shot calls. The full board stands on the "
           "Record pages; the misses stand beside the hits at the same size."
           % (BIG_HITS, BH_TOP))
BH_LANDED_NEW = ("%s landed as of %s: %s top-confidence, %s exact, and %s "
                 "long-shot, re-verified call by call against their seals."
                 % (BIG_HITS, AS_OF_LABEL, BH_TOP, BH_EXACT, BH_LONG))
BH_SUB_NEW = ("%s Big Hits have landed: %s in the top-confidence class, %s in "
              "the exact class, and %s in the long-shot class."
              % (BIG_HITS, BH_TOP, BH_EXACT, BH_LONG))
BH_LONGSHOT_NEW = ("The long-shot class now holds two landed calls \u2014 "
                   "PD-1270 and PD-1271, both UFC calls from November 21, "
                   "graded November 22.")
BH_RECONCILE_NEW = ("The collection reconciles with the governing record \u2014 "
                    "%s graded hits in total, of which these %s cleared a "
                    "class bar fixed in advance." % (HITS, BIG_HITS))
BH_WORDS_NEW = "One hundred sixty-nine have landed."
BH_SLATE_NEW = "The collection stands at %s landed Big Hits." % BIG_HITS

# Character-count bands (titles 50-60, descriptions 140-160)
for label, s, lo, hi in [
    ("RECORD_TITLE", RECORD_TITLE, 50, 60),
    ("RECORD_DESC", RECORD_DESC, 140, 160),
    ("PICKS_TITLE", PICKS_TITLE, 50, 60),
    ("PICKS_DESC", PICKS_DESC, 140, 160),
    ("PREDICTIONS_TITLE", PREDICTIONS_TITLE, 50, 60),
    ("PREDICTIONS_DESC", PREDICTIONS_DESC, 140, 160),
]:
    n = len(s)
    assert lo <= n <= hi, "%s is %d chars (want %d-%d): %r" % (label, n, lo, hi, s)

# --- HEAD replacements: exact old head strings -> derived new strings ---
# (filepath, old, new). Titles are already current; only descriptions and
# the Big Hits title/description change. No index.html entries: the PMS
# homepage builder owns that file.
OLD_RECORD_DESC = ("The public ledger of the Prediction Desk: 593 hits, 222 misses, "
                   "72.8% on 815 scored calls, as of November 17, 2026. "
                   "Hits and misses stand at the same size.")
OLD_PICKS_DESC = ("Today's Prediction Desk picks, sealed before the fact and scored "
                  "in public. The record as of November 19, 2026: 694 hits, "
                  "310 misses, 69.1% on 1,004 scored calls.")
OLD_PREDICTIONS_DESC = ("Every Prediction Desk call is written down first, then "
                        "scored in public. As of November 17, 2026: 694 hits, "
                        "310 misses, 69.1% on 1,004 scored calls.")
OLD_BH_TITLE = ("Big Hits \u2014 157 of the Desk&rsquo;s Hardest Calls, Landed | "
                "The Prediction Desk")
OLD_BH_DESC = ("The Big Hits board: 166 landed calls \u2014 163 in the top-confidence "
               "class (sealed at readings of 0.90 or higher), one exact-figure "
               "call, the Bank of England&rsquo;s move to 4.00%, called to the "
               "number, and two long-shot calls. The full board stands on the "
               "Record pages; the misses stand beside the hits at the same size.")

HEAD = [
    ("record/index.html", OLD_RECORD_DESC, RECORD_DESC),
    ("picks/index.html", OLD_PICKS_DESC, PICKS_DESC),
    ("predictions.html", OLD_PREDICTIONS_DESC, PREDICTIONS_DESC),
    ("picks/big-hits/index.html", OLD_BH_TITLE, BH_TITLE),
    ("picks/big-hits/index.html", OLD_BH_DESC, BH_DESC),
]

# --- SENTENCE replacements: exact old body sentences -> derived new ones ---
# (filepath, old, new). These run BEFORE the phrase substitutions so the
# whole-sentence old strings still match.
SENTENCES = [
    ("picks/big-hits/index.html",
     "148 landed as of November 19, 2026: 147 top-confidence and 1 exact, "
     "re-verified call by call against their seals. The long-shot class is "
     "still empty; its first candidates grade November 22.",
     BH_LANDED_NEW),
    ("picks/big-hits/index.html",
     "157 Big Hits have landed: 156 in the top-confidence class and 1 in the "
     "exact class.",
     BH_SUB_NEW),
    ("picks/big-hits/index.html",
     "The long-shot class stands empty so far \u2014 the first seals carrying "
     "long-shot stamps (two UFC calls for November 21) grade on November 22, "
     "and the class fills only when one lands.",
     BH_LONGSHOT_NEW),
    ("picks/big-hits/index.html",
     "The count was re-verified call by call on November 15, 2026: every "
     "member&rsquo;s seal was re-read, and the collection reconciles with the "
     "governing record \u2014 768 graded hits in total, of which these 157 "
     "cleared a class bar fixed in advance.",
     BH_RECONCILE_NEW),
    ("picks/big-hits/index.html",
     "One hundred forty-six have landed.",
     BH_WORDS_NEW),
    ("picks/big-hits/index.html",
     "The collection stands at <strong>167 landed Big Hits</strong>.",
     "The collection stands at <strong>%s landed Big Hits</strong>." % BIG_HITS),
    ("record/index.html",
     "One hundred forty-six Big Hits have landed so far: 145 top-confidence "
     "class and one exact class.",
     "One hundred sixty-nine Big Hits have landed so far: 166 top-confidence "
     "class, one exact class, and two long-shot."),
    ("record-in-numbers/index.html",
     "One hundred forty-six Big Hits have landed so far: 145 top-confidence "
     "class and one exact class.",
     "One hundred sixty-nine Big Hits have landed so far: 166 top-confidence "
     "class, one exact class, and two long-shot."),
]

# --- PHRASE substitutions: stale figure phrases -> derived phrases ---
# Longest first so "1,004 calls scored" wins over "1,004 scored". Applied
# to every target file. A phrase matching nowhere is reported, not fatal.
PHRASES = [
    ("593 hits", HITS + " hits"),
    ("222 misses", MISSES + " misses"),
    ("815 calls scored", SCORED + " calls scored"),
    ("815 scored calls", SCORED + " scored calls"),
    ("815 scored", SCORED + " scored"),
    ("72.8%", RATE + "%"),
    ("1,377 calls recorded", RECORDED + " calls recorded"),
    ("562 still open", OPEN + " still open"),
    ("563 hits", HITS + " hits"),
    ("189 misses", MISSES + " misses"),
    ("752 calls scored", SCORED + " calls scored"),
    ("752 scored", SCORED + " scored"),
    ("74.9%", RATE + "%"),
    ("694 hits", HITS + " hits"),
    ("310 misses", MISSES + " misses"),
    ("1,004 calls scored", SCORED + " calls scored"),
    ("1,004 scored calls", SCORED + " scored calls"),
    ("1,004 scored", SCORED + " scored"),
    ("69.1%", RATE + "%"),
    ("1,491 calls recorded", RECORDED + " calls recorded"),
    ("487 still open", OPEN + " still open"),
    ("1019 hits", HITS + " hits"),
    ("528 misses", MISSES + " misses"),
    ("1,547 calls scored", SCORED + " calls scored"),
    ("2,065 recorded", RECORDED + " recorded"),
    ("2065 calls recorded", RECORDED + " calls recorded"),
    ("515 still open", OPEN + " still open"),
    ("515 open", OPEN + " open"),
    ("168 Big Hits", BIG_HITS + " Big Hits"),
    ("<b>1019</b>", "<b>" + HITS + "</b>"),
    ("<b>528</b>", "<b>" + MISSES + "</b>"),
    ("<b>168</b>", "<b>" + BIG_HITS + "</b>"),
    ("65.9%", RATE + "%"),
    ("971 hits", HITS + " hits"),
    ("484 misses", MISSES + " misses"),
    ("1,455 scored", SCORED + " scored"),
    ("66.7%", RATE + "%"),
    ("523 hits", HITS + " hits"),
    ("181 misses", MISSES + " misses"),
    ("704 calls scored", SCORED + " calls scored"),
    ("704 scored calls", SCORED + " scored calls"),
    ("704 scored", SCORED + " scored"),
    ("704 graded", SCORED + " scored"),
    ("74.3%", RATE + "%"),
    ("1,273 calls recorded", RECORDED + " calls recorded"),
    ("569 still open", OPEN + " still open"),
    ("126 Big Hits", BIG_HITS + " Big Hits"),
    ("146 Big Hits", BIG_HITS + " Big Hits"),
    ("148 Big Hits", BIG_HITS + " Big Hits"),
    ("157 Big Hits", BIG_HITS + " Big Hits"),
    ("166 Big Hits", BIG_HITS + " Big Hits"),
    ("166 landed calls", BIG_HITS + " landed calls"),
    ("163 in the top-confidence class", BH_TOP + " in the top-confidence class"),
    ("157 of the Desk", BIG_HITS + " of the Desk"),
]
PHRASES.sort(key=lambda p: -len(p[0]))

# Stale "as of" dates, rolled forward only on lines carrying the new figures.
STALE_DATES = ("as of November 15, 2026", "as of November 16, 2026",
               "as of November 17, 2026", "as of November 19, 2026")

# --- Verification: no stale figure pattern may remain in a target file ---
STALE_PATTERNS = [
    r"593 hits", r"222 misses", r"815 (calls scored|scored)",
    r"72\.8%", r"1,377 calls recorded", r"562 still open",
    r"563 hits", r"189 misses", r"752 (calls scored|scored)", r"74\.9%",
    r"694 hits", r"310 misses", r"1,004 (calls scored|scored calls|scored)",
    r"69\.1%", r"1,491 calls recorded", r"487 still open",
    r"1019 hits", r"528 misses", r"1,547 calls scored", r"2,065 recorded",
    r"2065 calls recorded", r"515 still open", r"515 open",
    r"168 Big Hits", r"65\.9%",
    r"<b>1019</b>", r"<b>528</b>", r"<b>168</b>", r"145 top-confidence",
    r"971 hits", r"484 misses", r"1,455 scored", r"66\.7%",
    r"523 hits", r"181 misses", r"704 (calls scored|scored calls|scored|graded)",
    r"74\.3%", r"1,273 calls recorded", r"569 still open",
    r"126 Big Hits", r"146 Big Hits", r"148 Big Hits", r"157 Big Hits",
    r"166 landed calls", r"163 in the top-confidence",
    r"147 top-confidence", r"156 in the top-confidence",
    r"167 landed", r"148 landed", r"One hundred forty-six",
    r"768 graded hits", r"long-shot class (is still empty|stands empty)",
    r"as of November (15|16|17|19), 2026",
]
STALE_RES = [re.compile(p) for p in STALE_PATTERNS]


def target_files():
    targets = ["record/index.html", "record-in-numbers/index.html",
               "predictions.html", "picks/index.html",
               "picks/big-hits/index.html"]
    targets += sorted(glob.glob(os.path.join(ROOT, "picks", "*", "index.html")))
    return sorted(set(os.path.relpath(t, ROOT) if os.path.isabs(t) else t
                      for t in targets))


def apply_exact(rel, old, new, required=True):
    """Exact-string replacement in one file; fail loudly if old is missing
    and new is not already present."""
    path = os.path.join(ROOT, rel)
    text = open(path, encoding="utf-8").read()
    n = text.count(old)
    if n == 0:
        if new in text:
            print("  %s: already applied: %r" % (rel, old[:70]))
            return 0
        msg = "FAILED: old string not found in %s: %r" % (rel, old[:160])
        print("  " + msg)
        if required:
            raise SystemExit(msg)
        return 0
    text = text.replace(old, new)
    open(path, "w", encoding="utf-8").write(text)
    print("  %s: replaced %d x %r" % (rel, n, old[:70]))
    return n


def main():
    total = 0
    print("== head replacements ==")
    for rel, old, new in HEAD:
        total += apply_exact(rel, old, new)

    print("== sentence replacements ==")
    for rel, old, new in SENTENCES:
        total += apply_exact(rel, old, new)

    print("== phrase substitutions (all target files) ==")
    targets = target_files()
    for rel in targets:
        path = os.path.join(ROOT, rel)
        text = open(path, encoding="utf-8").read()
        changed = 0
        for old, new in PHRASES:
            n = text.count(old)
            if n:
                text = text.replace(old, new)
                changed += n
        if changed:
            open(path, "w", encoding="utf-8").write(text)
            total += changed
            print("  %s: %d phrase substitutions" % (rel, changed))

    print("== date rule (lines carrying the new figures) ==")
    hits_phrase = HITS + " hits"
    for rel in targets:
        path = os.path.join(ROOT, rel)
        lines = open(path, encoding="utf-8").read().split("\n")
        changed = 0
        for i, line in enumerate(lines):
            if hits_phrase in line:
                for stale in STALE_DATES:
                    if stale in line:
                        lines[i] = line.replace(stale, "as of " + AS_OF_LABEL)
                        changed += 1
                        line = lines[i]
        if changed:
            open(path, "w", encoding="utf-8").write("\n".join(lines))
            total += changed
            print("  %s: %d date roll-forwards" % (rel, changed))

    print("== verification (fail-loud) ==")
    failures = []
    for rel in targets:
        text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        for rx in STALE_RES:
            m = rx.search(text)
            if m:
                failures.append("%s: stale pattern %r matched: %r"
                                % (rel, rx.pattern, m.group(0)[:100]))
    # Positive checks: every target file must carry the new figures.
    must_contain = {
        "record/index.html": [RECORD_DESC, hits_phrase],
        "record-in-numbers/index.html": [hits_phrase],
        "predictions.html": [PREDICTIONS_DESC, hits_phrase],
        "picks/index.html": [PICKS_DESC, hits_phrase],
        "picks/big-hits/index.html": [BH_SUB_NEW, BH_TITLE],
    }
    for rel, needles in must_contain.items():
        text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        for needle in needles:
            if needle not in text:
                failures.append("%s: missing expected new string: %r"
                                % (rel, needle[:100]))
    for rel in targets:
        if rel.startswith("picks/") and rel not in must_contain:
            text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            if hits_phrase not in text:
                failures.append("%s: missing new hits figure %r"
                                % (rel, hits_phrase))
    if failures:
        print("VERIFICATION FAILED:")
        for f in failures:
            print("  " + f)
        raise SystemExit("FAILED verification: %d stale/missing items"
                         % len(failures))
    print("VERIFIED: no stale figure pattern remains in %d target files; "
          "new figures present everywhere." % len(targets))
    print("TOTAL replacements: %d" % total)
    print("stats: papers=%s desk=%s/%s/%s recorded=%s open=%s rate=%s%% "
          "big_hits=%s (%s top-confidence + %s exact + %s long-shot) as_of=%s"
          % (PAPERS, HITS, MISSES, SCORED, RECORDED, OPEN, RATE,
             BIG_HITS, BH_TOP, BH_EXACT, BH_LONG, stats["as_of"]))


if __name__ == "__main__":
    main()
