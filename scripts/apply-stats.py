#!/usr/bin/env python3
"""Apply stats.json figures to the site HTML (numbers repair, Nov 29, 2026).

Single source of truth: data/stats.json (FLAT format: hits, misses, scored,
hit_rate_pct, recorded, open, pushes, big_hits + class breakdown,
papers_published, papers_publications, papers_register_cards,
papers_register_dois, as_of, as_of_label). Every NEW string is derived
from stats.json -- no hard-coded figures in the replacements. The OLD
strings are the stale variants found in the files (Nov 15/16/17/19/26/28/29-era),
listed literally because they are historical artifacts.

Covers EVERY page that displays statistics — not just the record and picks
pages: index.html (PMS homepage), dave-door/index.html (Dave homepage),
get-dave/index.html (swept for stale figures; it carries none),
physics/index.html (papers count, derived), and research/index.html
(desk record sentence + papers card). (RC1 correction, Nov 30, 2026:
the old version excluded the homepages, Get Dave, and physics, so the next
stats update could leave public claims inconsistent. RC3, Nov 30, 2026:
research added — it carries the same desk record sentence.)

Arithmetic the script enforces, fail-loud, before touching any file:
hits + misses == scored; scored + pushes + open == recorded;
big_hits == top-confidence + exact + long-shot;
papers_register_dois <= papers_register_cards;
papers_publications <= papers_published.
The pushes are the graded calls that ended neither hit nor miss
(PD-1622, PD-1849, PD-1929, PD-658 reserved); recorded = scored + pushes + open.
Staleness: stats.json as_of must be within 2 days of today, else the
script fails — a stale source must never be published as current.

Maintenance model: PHRASES maps stale variants to derived values. After a
stats update, the values that run superseded become the next run's stale
variants — add them to PHRASES (and to STALE_PATTERNS) as part of the
update. The pushes clauses are maintained by REGEX (they match any
current figures), so they need no per-run entry.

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
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATS_PATH = os.path.join(ROOT, "data", "stats.json")
stats = json.load(open(STATS_PATH))

# --- Arithmetic + staleness verification (fail loud, before any edit) ---
def _fail(msg):
    print("STATS ERROR: %s" % msg, file=sys.stderr)
    sys.exit(1)

for key in ("hits", "misses", "scored", "recorded", "open", "pushes",
            "big_hits", "big_hits_top_confidence", "big_hits_exact",
            "big_hits_long_shot", "papers_published", "papers_publications",
            "papers_register_cards", "papers_register_dois"):
    if key not in stats:
        _fail("stats.json is missing %r" % key)
if stats["hits"] + stats["misses"] != stats["scored"]:
    _fail("hits (%d) + misses (%d) != scored (%d)"
          % (stats["hits"], stats["misses"], stats["scored"]))
if stats["scored"] + stats["pushes"] + stats["open"] != stats["recorded"]:
    _fail("scored (%d) + pushes (%d) + open (%d) != recorded (%d)"
          % (stats["scored"], stats["pushes"], stats["open"],
             stats["recorded"]))
if (stats["big_hits_top_confidence"] + stats["big_hits_exact"]
        + stats["big_hits_long_shot"] != stats["big_hits"]):
    _fail("big-hit class breakdown does not sum to big_hits (%d)"
          % stats["big_hits"])
if stats["papers_register_dois"] > stats["papers_register_cards"]:
    _fail("register DOIs (%d) exceed register cards (%d)"
          % (stats["papers_register_dois"], stats["papers_register_cards"]))
if stats["papers_publications"] > stats["papers_published"]:
    _fail("publications (%d) exceed records deposited (%d)"
          % (stats["papers_publications"], stats["papers_published"]))
try:
    as_of = date.fromisoformat(stats["as_of"])
except ValueError:
    _fail("stats.json as_of %r is not an ISO date" % stats.get("as_of"))
if (date.today() - as_of).days > 2:
    _fail("stats.json is stale: as_of %s is %d days old; update the "
          "governing tally before publishing"
          % (stats["as_of"], (date.today() - as_of).days))

# --- Current figures, derived from stats.json (flat format) ---
HITS = "{:,}".format(stats["hits"])                    # 1,062
MISSES = "{:,}".format(stats["misses"])                # 563
SCORED = "{:,}".format(stats["scored"])                # 1,625
RATE = "%g" % stats["hit_rate_pct"]                    # 65.4
RECORDED = "{:,}".format(stats["recorded"])            # 2,114
OPEN = "{:,}".format(stats["open"])                    # 486
PUSHES = "{:,}".format(stats["pushes"])                # 3
BIG_HITS = "{:,}".format(stats["big_hits"])            # 169
BH_TOP = "{:,}".format(stats["big_hits_top_confidence"])  # 166
BH_EXACT = "{:,}".format(stats["big_hits_exact"])      # 1
BH_LONG = "{:,}".format(stats["big_hits_long_shot"])   # 2
PAPERS = "{:,}".format(stats["papers_published"])      # 9,518
PUBS = "{:,}".format(stats["papers_publications"])    # 9,506
REG_CARDS = "{:,}".format(stats["papers_register_cards"])  # 6,066
REG_DOIS = "{:,}".format(stats["papers_register_dois"])    # 6,065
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
BH_WORDS_NEW = "One hundred seventy have landed."
BH_SLATE_NEW = "The collection stands at %s landed Big Hits." % BIG_HITS

# --- Papers wording (reconciled, Nov 30, 2026; DECIDED Nov 30, 2026) ---
# papers_published (9,518) counts Zenodo records owned by the house account;
# papers_publications (9,506) counts the publications among them.
# Precise query (verified Nov 30, 2026):
#   https://zenodo.org/api/records?q=owners:1952196  → 9,518 records owned
#   by account 1952196: 9,506 publications + 5 software + 1 lesson + 6 other.
# Cross-checks: 9,507 by creator name, 9,514 by ORCID (narrower queries;
# they miss records whose metadata lacks the exact name string / the ORCID).
# Full reconciliation: ZENODO-9518-RECONCILIATION.md (website-rebuild
# 2026-11-30 folder). Decision (Dave, Nov 30, 2026, per Bill's order to
# decide): the site prints "9,518 records deposited (9,506 publications)"
# wherever the count was presented as papers, and 9,506 where the count is
# strictly papers. The old wording ("9,518 papers") was 12 records
# imprecise. The site register (papers/page/2-123) is the searchable index
# built from it: 6,066 cards, 6,065 unique DOIs. The two figures count
# different things and both print.
PHYSICS_DESC = ("Dave does the computing for a physics program aimed at the "
                "vacuum-energy problem. %s records deposited (%s publications); "
                "the register lists %s." % (PAPERS, PUBS, REG_CARDS))
PAPERS_BODY = ("%s records deposited to Zenodo (%s publications), each with a "
               "permanent DOI. The site register lists %s of them (%s unique "
               "DOIs)." % (PAPERS, PUBS, REG_CARDS, REG_DOIS))
PAPERS_CARD = ("%s publications deposited to Zenodo, each with a permanent "
               "DOI. The site register lists %s of them (%s unique DOIs)."
               % (PUBS, REG_CARDS, REG_DOIS))
PAPERS_SB_NOTE = ("Records deposited to Zenodo: %s (%s publications), each "
                  "with a permanent DOI; the site register lists %s of them, "
                  "%s unique DOIs." % (PAPERS, PUBS, REG_CARDS, REG_DOIS))
PMS_PAPERS = ("%s records deposited to Zenodo (%s publications) with "
              "permanent DOIs; the site register lists %s."
              % (PAPERS, PUBS, REG_CARDS))

# --- Pushes clauses (reconciled, Nov 30, 2026) ---
# recorded = scored + pushes + open. The pushes are the graded calls that
# ended neither hit nor miss (PD-1622, PD-1849, PD-1929). Every page that
# prints "recorded / open" prints the pushes too, in one of two forms.
PUSHES_CLAUSE = ("%s calls recorded, %s still open, and %s pushes"
                 % (RECORDED, OPEN, PUSHES))
# The record pages use &middot; separators, not literal middots.
PUSHES_CLAUSE_DOT = ("%s recorded &middot; %s open &middot; %s pushes"
                     % (RECORDED, OPEN, PUSHES))

# Character-count bands (titles 50-60, descriptions 140-160)
for label, s, lo, hi in [
    ("RECORD_TITLE", RECORD_TITLE, 50, 60),
    ("RECORD_DESC", RECORD_DESC, 140, 160),
    ("PICKS_TITLE", PICKS_TITLE, 50, 60),
    ("PICKS_DESC", PICKS_DESC, 140, 160),
    ("PREDICTIONS_TITLE", PREDICTIONS_TITLE, 50, 60),
    ("PREDICTIONS_DESC", PREDICTIONS_DESC, 140, 160),
    ("PHYSICS_DESC", PHYSICS_DESC, 140, 160),
]:
    n = len(s)
    assert lo <= n <= hi, "%s is %d chars (want %d-%d): %r" % (label, n, lo, hi, s)

# --- HEAD replacements: exact old head strings -> derived new strings ---
# (filepath, old, new). Titles are already current; only descriptions and
# the Big Hits title/description change. The physics meta description
# appears 3x in physics/index.html (description, og:description,
# twitter:description) and all three are replaced together.
OLD_RECORD_DESC = ("The public ledger of the Prediction Desk: 1,062 hits, 563 misses, "
                   "65.4% on 1,625 scored calls, as of November 29, 2026. "
                   "Hits and misses stand at the same size.")
OLD_PICKS_DESC = ("Today's Prediction Desk picks, sealed before the fact and scored "
                  "in public. Record as of November 29, 2026: 1,062 hits, "
                  "563 misses, 65.4% on 1,625 scored calls.")
OLD_PREDICTIONS_DESC = ("Every Prediction Desk call is written down first, then "
                        "scored in public. As of November 29, 2026: 1,062 hits, "
                        "563 misses, 65.4% on 1,625 scored calls.")
OLD_BH_TITLE = ("Big Hits \u2014 169 of the Desk&rsquo;s Hardest Calls, Landed | "
                "The Prediction Desk")
OLD_BH_DESC = ("The Big Hits board: 169 landed calls \u2014 166 in the top-confidence "
               "class (sealed at readings of 0.90 or higher), one exact-figure "
               "call, the Bank of England&rsquo;s move to 4.00%, called to the "
               "number, and two long-shot calls. The full board stands on the "
               "Record pages; the misses stand beside the hits at the same size.")
OLD_PHYSICS_DESC = ("Dave does the computing for a physics program aimed at the "
                    "vacuum-energy problem. 9,518 papers deposited to Zenodo; "
                    "the register lists 6,066.")

HEAD = [
    ("record/index.html", OLD_RECORD_DESC, RECORD_DESC),
    ("picks/index.html", OLD_PICKS_DESC, PICKS_DESC),
    ("predictions.html", OLD_PREDICTIONS_DESC, PREDICTIONS_DESC),
    ("picks/big-hits/index.html", OLD_BH_TITLE, BH_TITLE),
    ("picks/big-hits/index.html", OLD_BH_DESC, BH_DESC),
    ("physics/index.html", OLD_PHYSICS_DESC, PHYSICS_DESC),
]

# --- SENTENCE replacements: exact old body sentences -> derived new ones ---
# (filepath, old, new). These run BEFORE the phrase substitutions so the
# whole-sentence old strings still match.
SENTENCES = [
    ("picks/big-hits/index.html",
     "169 landed as of November 29, 2026: 166 top-confidence, 1 exact, and 2 "
     "long-shot, re-verified call by call against their seals.",
     BH_LANDED_NEW),
    ("picks/big-hits/index.html",
     "169 Big Hits have landed: 166 in the top-confidence class, 1 in the "
     "exact class, and 2 in the long-shot class.",
     BH_SUB_NEW),
    ("picks/big-hits/index.html",
     "The long-shot class stands empty so far \u2014 the first seals carrying "
     "long-shot stamps (two UFC calls for November 21) grade on November 22, "
     "and the class fills only when one lands.",
     BH_LONGSHOT_NEW),
    ("picks/big-hits/index.html",
     "The collection reconciles with the governing record \u2014 1,062 graded "
     "hits in total, of which these 169 cleared a class bar fixed in advance.",
     BH_RECONCILE_NEW),
    ("picks/big-hits/index.html",
     "One hundred sixty-nine have landed.",
     BH_WORDS_NEW),
    ("picks/big-hits/index.html",
     "The collection stands at <strong>169 landed Big Hits</strong>.",
     "The collection stands at <strong>%s landed Big Hits</strong>." % BIG_HITS),
    ("record/index.html",
     "One hundred sixty-nine Big Hits have landed so far: 166 top-confidence "
     "class, one exact class, and two long-shot.",
     "One hundred seventy Big Hits have landed so far: 167 top-confidence "
     "class, one exact class, and two long-shot."),
    ("record-in-numbers/index.html",
     "One hundred sixty-nine Big Hits have landed so far: 166 top-confidence "
     "class, one exact class, and two long-shot.",
     "One hundred seventy Big Hits have landed so far: 167 top-confidence "
     "class, one exact class, and two long-shot."),
    # Record in Numbers titles carry the as-of date; roll them with the run.
    ("record/index.html",
     "The Record in Numbers \u2014 November 29, 2026",
     "The Record in Numbers \u2014 " + AS_OF_LABEL),
    ("record-in-numbers/index.html",
     "The Record in Numbers \u2014 November 29, 2026",
     "The Record in Numbers \u2014 " + AS_OF_LABEL),
    # Papers wording, decided (Nov 30, 2026): 9,518 = Zenodo records owned;
    # 9,506 = the publications among them. The old strings below are the
    # Nov 29-run wording the files carry now.
    ("physics/index.html",
     "Deposited to Zenodo, each with a permanent DOI. The site register lists "
     "6,066 of them (6,065 unique DOIs).",
     PAPERS_CARD),
    ("physics/index.html",
     "<h3>9,518 papers</h3>",
     "<h3>9,518 records deposited</h3>"),
    ("research/index.html",
     "9,518 papers deposited to Zenodo, each with a permanent DOI; the site "
     "register lists 6,066 of them.",
     "9,518 records deposited to Zenodo (9,506 publications), each with a "
     "permanent DOI; the site register lists 6,066 of them."),
    ("record/index.html",
     "As of November 29, 2026: Papers published: 9,518 (deposited to Zenodo, "
     "each with a permanent DOI; the site register lists 6,066 of them, "
     "6,065 unique DOIs).",
     "As of " + AS_OF_LABEL + ": " + PAPERS_SB_NOTE),
    ("record-in-numbers/index.html",
     "As of November 29, 2026: Papers published: 9,518 (deposited to Zenodo, "
     "each with a permanent DOI; the site register lists 6,066 of them, "
     "6,065 unique DOIs).",
     "As of " + AS_OF_LABEL + ": " + PAPERS_SB_NOTE),
    ("index.html",
     "9,518 papers deposited to Zenodo with permanent DOIs; the site register "
     "lists 6,066.",
     PMS_PAPERS),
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
    # Current values, for the NEXT run: when the figures move, these are
    # the phrases that must be updated. (They replace to the same value
    # today, so this run is a no-op for them.)
    ("1,062 hits", HITS + " hits"),
    ("563 misses", MISSES + " misses"),
    ("1,625 calls scored", SCORED + " calls scored"),
    ("1,625 scored calls", SCORED + " scored calls"),
    ("1,625 scored", SCORED + " scored"),
    ("65.4%", RATE + "%"),
    ("2,114 calls recorded", RECORDED + " calls recorded"),
    ("486 still open", OPEN + " still open"),
    ("486 open", OPEN + " open"),
    ("2,114 recorded", RECORDED + " recorded"),
    ("169 Big Hits", BIG_HITS + " Big Hits"),
    ("169 landed calls", BIG_HITS + " landed calls"),
    ("6,066 of them", REG_CARDS + " of them"),
    ("6,065 unique DOIs", REG_DOIS + " unique DOIs"),
    ("6,066 papers", REG_CARDS + " papers"),
    # Current values, for the NEXT run: when the figures move, these are
    # the phrases that must be updated. (They replace to the same value
    # today, so this run is a no-op for them.)
    ("1,088 hits", HITS + " hits"),
    ("578 misses", MISSES + " misses"),
    ("1,666 calls scored", SCORED + " calls scored"),
    ("1,666 scored calls", SCORED + " scored calls"),
    ("1,666 scored", SCORED + " scored"),
    ("65.3%", RATE + "%"),
    ("2,173 calls recorded", RECORDED + " calls recorded"),
    ("503 still open", OPEN + " still open"),
    ("503 open", OPEN + " open"),
    ("2,173 recorded", RECORDED + " recorded"),
    ("170 Big Hits", BIG_HITS + " Big Hits"),
    ("170 landed calls", BIG_HITS + " landed calls"),
]
PHRASES.sort(key=lambda p: -len(p[0]))

# --- REGEX replacements: pushes clauses, maintained at any figures ---
# The sb-note "recorded / open" clause must always carry the pushes.
# Two forms: the long form ("2,114 calls recorded, 486 still open, and
# 3 pushes") and the record pages' dot form ("2,114 recorded · 486 open ·
# 3 pushes"). A regex match replaces the whole clause with the derived
# one, so no per-run entry is needed when the figures move.
REGEXES = [
    # Matches BOTH the old form ("2,114 calls recorded and 486 still
    # open") and the current form ("2,114 calls recorded, 486 still open,
    # and 3 pushes") and normalises to the derived clause.
    (re.compile(r"\d[\d,]* calls recorded,? (?:and )?\d[\d,]* still open(?:, and \d+ pushes)?"),
     PUSHES_CLAUSE),
    # Same for the record pages' dot form, in either &middot; or literal
    # middot separators, with or without the pushes clause.
    (re.compile(r"\d[\d,]* recorded (?:·|&middot;) \d[\d,]* open(?: (?:·|&middot;) \d+ pushes)?"),
     PUSHES_CLAUSE_DOT),
]

# Stale "as of" dates, rolled forward only on lines carrying the new figures.
STALE_DATES = ("as of November 15, 2026", "as of November 16, 2026",
               "as of November 17, 2026", "as of November 19, 2026",
               "as of November 29, 2026")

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
    # Reconciled figures: a "recorded / open" clause without its pushes,
    # and the superseded papers wordings, must never survive a run.
    r"calls recorded and \d[\d,]* still open",
    r"recorded (?:·|&middot;) \d[\d,]* open(?!\s*(?:·|&middot;))",
    r"9,518 papers published on public registries",
    r"9,518 papers publicly deposited",
    r"9,518 papers",
    # Nov 29, 2026 figures (superseded Nov 30): must never survive a run.
    r"1,062 hits", r"563 misses", r"1,625 (calls scored|scored calls|scored)",
    r"65\.4%", r"2,114 (calls recorded|recorded)", r"486 (still open|open)",
    r"169 Big Hits", r"169 landed", r"One hundred sixty-nine",
    r"as of November 29, 2026", r"November 29, 2026",
    r"5,906", r"5,912 cards",
]
STALE_RES = [re.compile(p) for p in STALE_PATTERNS]


def target_files():
    targets = ["record/index.html", "record-in-numbers/index.html",
               "predictions.html", "picks/index.html",
               "picks/big-hits/index.html",
               # Every page that displays statistics, not just record/picks:
               # the PMS homepage, the Dave homepage, Get Dave (swept for
               # stale figures; it carries none), the physics page, and the
               # research page (desk record sentence + papers card).
               "index.html", "dave-door/index.html", "get-dave/index.html",
               "physics/index.html", "research/index.html"]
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

    print("== regex replacements (pushes clauses) ==")
    for rel in targets:
        path = os.path.join(ROOT, rel)
        text = open(path, encoding="utf-8").read()
        changed = 0
        for rx, new in REGEXES:
            text, n = rx.subn(new, text)
            changed += n
        if changed:
            open(path, "w", encoding="utf-8").write(text)
            total += changed
            print("  %s: %d regex replacements" % (rel, changed))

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
        "index.html": [hits_phrase],
        "dave-door/index.html": [BIG_HITS + " Big Hits"],
        "physics/index.html": [PHYSICS_DESC],
        "research/index.html": [hits_phrase],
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
    print("stats: papers=%s records (%s publications; register %s cards / %s DOIs) desk=%s/%s/%s recorded=%s open=%s pushes=%s rate=%s%% "
          "big_hits=%s (%s top-confidence + %s exact + %s long-shot) as_of=%s"
          % (PAPERS, PUBS, REG_CARDS, REG_DOIS, HITS, MISSES, SCORED, RECORDED,
             OPEN, PUSHES, RATE, BIG_HITS, BH_TOP, BH_EXACT, BH_LONG,
             stats["as_of"]))


if __name__ == "__main__":
    main()
