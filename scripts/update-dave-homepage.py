#!/usr/bin/env python3
"""Verify the current Dave homepage copy in dave-door/index.html.

This script used to WRITE the Nov 17 homepage copy. It was rewritten as a
VERIFIER on 2026-11-30 (SEO repair) because re-running the old writer would
revert the Nov 29 wins-leading homepage (Bill's order). It writes nothing.

It asserts the current copy is present and the old Nov 17 meta description
is absent, prints "current copy verified", and exits 0. It exits 1 (fail
loudly) if any check fails. The old COPY block and the old NEW_TITLE /
NEW_DESC constants are gone: the old copy cannot be written back by any
future run of this script.

Note: the Big Hits count in the door copy is the Dave site builder's to keep
current (it was 168 when the copy was written Nov 29; the desk has since
landed its 169th), so the verifier asserts the wins-leading intro and the
count line's shape, not the number itself.

Run from the repo root:  python3 scripts/update-dave-homepage.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "dave-door", "index.html")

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


def main():
    text = open(PATH, encoding="utf-8").read()
    failures = []
    if EXPECTED_DESC not in text:
        failures.append("current meta description missing: %r" % EXPECTED_DESC)
    if EXPECTED_INTRO not in text:
        failures.append("wins-leading intro missing: %r" % EXPECTED_INTRO)
    if EXPECTED_COUNT_LINE not in text:
        failures.append("Big Hits count line missing: %r" % EXPECTED_COUNT_LINE)
    if OLD_DESC in text:
        failures.append("old Nov 17 meta description still present")
    if failures:
        for f in failures:
            print("FAILED: %s" % f)
        raise SystemExit(1)
    print("current copy verified: dave-door/index.html carries the Nov 29 "
          "wins-leading homepage (%d bytes)" % len(text))


if __name__ == "__main__":
    main()
