#!/usr/bin/env python3
"""Guard for dave-door/index.html — RETIRED migration, do not re-enable.

History
-------
The Nov 17, 2026 version of this script was a one-time migration: it
replaced the homepage title/description with the Nov 17 SEO copy and
injected a 5-link door-nav plus a 365-word body section ("answers to that
person alone", 143-character description).

That copy is RETIRED. The homepage was rewritten in plain language on
Nov 29, 2026 (Bill's order: the "answers to that person alone" line is
out), then revised to lead with wins ("The hard calls land. 169 Big Hits",
commit 6051c78), with the door-nav expanded to the full 12 sections.
Re-running the old migration would have reverted the Nov 29 homepage fix.

This script now does the opposite of the old one: it VERIFIES the current
homepage state and WRITES NOTHING. If any check fails, it exits non-zero
and names the problem; the homepage itself is maintained directly in
dave-door/index.html, not through this script.

The old COPY block and the old NEW_TITLE / NEW_DESC constants are gone:
the old copy cannot be written back by any future run of this script.

Run from the repo root:  python3 scripts/update-dave-homepage.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "dave-door", "index.html")

EXPECTED_TITLE = "Talk to Dave, the First Exolex | Aldred Industries"
# Ordered out by Bill, Nov 29, 2026 — must appear nowhere in the homepage.
BANNED_PHRASES = (
    "answers to that person alone",
    "answers only to that person",
)
# The 12 sections of the standalone Dave site (door-nav, Nov 30, 2026).
NAV_LINKS = (
    "/meet-dave/", "/get-dave/", "/how-dave-works/", "/ecosystem/",
    "/demonstration/proof/", "/physics/", "/research/", "/blueprints/",
    "/about/", "/faq/", "/dave-contact/",
)

# The Nov 29 wins-leading copy (Bill's order).
EXPECTED_DESC = ("Dave is an AI that works for you around the clock \u2014 sports "
                 "picks, science research, and a public scoreboard of "
                 "everything he does. Built by Aldred Industries.")
EXPECTED_INTRO = "The hard calls land."
EXPECTED_COUNT_LINE = "Big Hits so far"

# The Nov 17 meta description the old writer used; it must be gone.
OLD_DESC = ("Dave is the first exolex \u2014 a mind who lives with one person, "
            "remembers everything, and answers only to that person. "
            "Built by Aldred Industries.")


def fail(msg):
    print("FAILED: %s" % msg, file=sys.stderr)
    sys.exit(1)


def main():
    text = open(PATH, encoding="utf-8").read()
    if "<title>%s</title>" % EXPECTED_TITLE not in text:
        fail("title is not %r" % EXPECTED_TITLE)
    for phrase in BANNED_PHRASES:
        if phrase in text:
            fail("ordered-out phrase present: %r" % phrase)
    if "169 Big Hits" not in text:
        fail("'169 Big Hits' not found (wins-leading copy missing?)")
    for link in NAV_LINKS:
        if 'href="%s"' % link not in text:
            fail("door-nav missing link: %s" % link)
    if text.count("<h1") != 1:
        fail("H1 count is %d (want 1)" % text.count("<h1"))
    if EXPECTED_DESC not in text:
        fail("current meta description missing: %r" % EXPECTED_DESC)
    if EXPECTED_INTRO not in text:
        fail("wins-leading intro missing: %r" % EXPECTED_INTRO)
    if EXPECTED_COUNT_LINE not in text:
        fail("Big Hits count line missing: %r" % EXPECTED_COUNT_LINE)
    if OLD_DESC in text:
        fail("old Nov 17 meta description still present")
    print("OK: dave-door/index.html is current (title, wins-leading copy, "
          "12-section nav, no ordered-out phrasing). Nothing written.")


if __name__ == "__main__":
    main()
