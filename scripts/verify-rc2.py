#!/usr/bin/env python3
"""RC2 full verification suite — release-candidate-2026-11-30.
Committed to the repo as scripts/verify-rc2.py in RC3 (Nov 30, 2026) so
verification is reproducible from the tree. Run from the repo root.

Runs in the repo root. Checks:
 1. Sitemaps (root + generated): counts, duplicates, cross-domain,
    every listed URL resolves to a real non-stub non-noindex file.
 2. JSON-LD: every application/ld+json block in every .html parses.
 3. Canonical/indexability: dist robots name only their own host;
    sitemap URLs' files exist and are indexable.
 4. Stale numbers: no stale figure pattern in any HTML file.
 5. Internal links: every href/src target exists (files or index dirs).
 6. Ordered-out phrase: zero occurrences of "answers to that person alone".
 7. "25-seal": zero occurrences.
Usage: python3 verify-rc2.py [repo-root] — prints PASS/FAIL per check
and exits non-zero on any failure.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
failures = []


def fail(msg):
    failures.append(msg)
    print("FAIL:", msg)


def sitemap_urls(path):
    tree = ET.parse(path)
    root = tree.getroot()
    if root.tag == NS + "sitemapindex":
        out = []
        for sm in root.iter(NS + "sitemap"):
            loc = sm.find(NS + "loc").text
            out.append(loc)
        return ("index", out)
    return ("urlset", [e.text for e in root.iter(NS + "loc")])


def file_for_url(url, host):
    """Map a sitemap URL to a repo file. Returns (path, reason) or None."""
    assert url.startswith(host + "/"), url
    p = url[len(host):].strip("/")
    if p == "":
        return ("dave-door/index.html" if "daveexolex" in host
                else "index.html", "homepage")
    cand = os.path.join(ROOT, p)
    if os.path.isfile(cand):
        return (os.path.relpath(cand, ROOT), "file")
    if os.path.isdir(cand):
        idx = os.path.join(cand, "index.html")
        if os.path.isfile(idx):
            return (os.path.relpath(idx, ROOT), "dir-index")
    return None


def is_stub_or_noindex(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            head = f.read(4096)
    except OSError:
        return "unreadable"
    if "http-equiv=\"refresh\"" in head or 'http-equiv="refresh"' in head:
        return "meta-refresh stub"
    if "noindex" in head:
        return "noindex"
    return None


# ---- 1. Sitemaps ----
print("== 1. Sitemaps ==")
for label, root_file, dist_file, host in [
        ("Dave", "sitemap-dave.xml", "dist-dave/sitemap-dave.xml",
         "https://daveexolex.com"),
        ("PMS", "sitemap-pms.xml", "dist-pms/sitemap-pms.xml",
         "https://premiummarketingsolutionsllc.com")]:
    _, root_urls = sitemap_urls(os.path.join(ROOT, root_file))
    _, dist_urls = sitemap_urls(os.path.join(ROOT, dist_file))
    print("%s: root %d, dist %d" % (label, len(root_urls), len(dist_urls)))
    if len(root_urls) != len(dist_urls):
        fail("%s sitemap count mismatch root %d vs dist %d"
             % (label, len(root_urls), len(dist_urls)))
    if len(root_urls) != len(set(root_urls)):
        fail("%s root sitemap has duplicates" % label)
    if len(dist_urls) != len(set(dist_urls)):
        fail("%s dist sitemap has duplicates" % label)
    other = ("https://premiummarketingsolutionsllc.com"
             if "daveexolex" in host else "https://daveexolex.com")
    bad = [u for u in root_urls if not u.startswith(host + "/")]
    if bad:
        fail("%s root sitemap has %d non-%s URLs, e.g. %s"
             % (label, len(bad), host, bad[:3]))
    bad = [u for u in dist_urls if not u.startswith(host + "/")]
    if bad:
        fail("%s dist sitemap has %d non-%s URLs" % (label, len(bad), host))
    if set(root_urls) != set(dist_urls):
        fail("%s root vs dist sitemap URL sets differ (%d only-root, %d only-dist)"
             % (label, len(set(root_urls) - set(dist_urls)),
                len(set(dist_urls) - set(root_urls))))
    missing = 0
    for u in root_urls:
        got = file_for_url(u, host)
        if got is None:
            fail("%s sitemap URL has no file: %s" % (label, u))
            missing += 1
            continue
        reason = is_stub_or_noindex(os.path.join(ROOT, got[0]))
        if reason:
            fail("%s sitemap URL is %s: %s" % (label, reason, u))
    if missing == 0:
        print("%s: all %d URLs resolve to real indexable files"
              % (label, len(root_urls)))
# sitemap index
kind, idx = sitemap_urls(os.path.join(ROOT, "sitemap.xml"))
print("root sitemap.xml index lists:", idx)
if kind != "index":
    fail("root sitemap.xml is not an index")

# ---- 2. JSON-LD + 3. robots + 4/6/7. stale patterns ----
print("== 2/3/4. JSON-LD, robots, stale patterns ==")
LD_RE = re.compile(
    r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
    re.DOTALL | re.IGNORECASE)
ld_files, ld_blocks, ld_bad = 0, 0, 0
STALE = [
    ("971/484", "Nov 26 desk figures"),
    ("593/222", "Nov 17 desk figures"),
    ("563/189", "Nov 16 desk figures"),
    ("694/310", "picks-hub figures"),
    ("1019/528", "Nov 28 desk figures"),
    ("65.9%", "Nov 28 rate"),
    ("168 Big Hits", "stale Big Hits (now 170)"),
    ("169 Big Hits", "Nov 29 Big Hits (now 170)"),
    # NOTE: bare "65.4%" is deliberately NOT listed — it also matches a
    # science figure (world-problems/water: "49.3–65.4% of alumina
    # capacity"). The Nov 29 rate is guarded by the hits/misses/scored
    # phrases above, which have no such collision.
    ("1,062 hits", "Nov 29 hits (now 1,088)"),
    ("563 misses", "Nov 29 misses (now 578)"),
    ("1,625 calls scored", "Nov 29 scored (now 1,666)"),
    ("2,114 calls recorded", "Nov 29 recorded (now 2,173)"),
    ("486 still open", "Nov 29 open (now 503)"),
    ("November 29, 2026", "Nov 29 as-of date (now November 30, 2026)"),
    ("9,518 papers", "superseded papers wording (now 9,518 records, 9,506 publications)"),
    ("25-seal", "unverified politics figure"),
    ("answers to that person alone", "ordered-out phrase"),
    ("9,507 papers", "narrow Zenodo query as papers figure"),
    ("9,514 papers", "narrow Zenodo query as papers figure"),
]
stale_hits = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames
                   if d not in (".git", "__pycache__", "node_modules")]
    for fn in filenames:
        if not fn.endswith(".html"):
            continue
        path = os.path.join(dirpath, fn)
        rel = os.path.relpath(path, ROOT)
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        blocks = LD_RE.findall(text)
        if blocks:
            ld_files += 1
            for b in blocks:
                ld_blocks += 1
                try:
                    json.loads(b)
                except json.JSONDecodeError as e:
                    ld_bad += 1
                    fail("JSON-LD does not parse in %s: %s" % (rel, e))
        for pat, what in STALE:
            if pat in text:
                for m in re.finditer(re.escape(pat), text):
                    ln = text.count("\n", 0, m.start()) + 1
                    stale_hits.append((rel, ln, pat, what))
print("JSON-LD: %d blocks in %d files, %d unparseable"
      % (ld_blocks, ld_files, ld_bad))
if ld_bad:
    fail("JSON-LD parse failures: %d" % ld_bad)
for rel, ln, pat, what in stale_hits:
    fail("stale pattern %r (%s) in %s:%d" % (pat, what, rel, ln))
if not stale_hits:
    print("stale patterns: none in any HTML file")
for label, path, host in [
        ("dist-dave", "dist-dave/robots.txt", "daveexolex.com"),
        ("dist-pms", "dist-pms/robots.txt", "premiummarketingsolutionsllc.com")]:
    with open(os.path.join(ROOT, path)) as f:
        robots = f.read()
    other = ("premiummarketingsolutionsllc.com" if "daveexolex" in host
             else "daveexolex.com")
    if other in robots:
        fail("%s robots.txt names the other host" % label)
    if host not in robots:
        fail("%s robots.txt does not name its own host" % label)
print("robots: host-separated OK")

# ---- 5. Internal links ----
print("== 5. Internal links ==")


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        for attr in ("href", "src", "poster"):
            if attr in d and d[attr]:
                self.links.append((tag, attr, d[attr]))


ENDPOINTS = ("/chat", "/api/")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "tel:", "javascript:",
                 "data:", "ftp:", "#")
SKIP_CONTAINS = ("{{", "}}", "${", " ", "\n", "\t")
total, broken = 0, 0
broken_list = []
html_files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames
                   if d not in (".git", "__pycache__", "node_modules")]
    for fn in filenames:
        if fn.endswith(".html"):
            html_files.append(os.path.join(dirpath, fn))


def resolve(src_dir, target):
    target = target.split("#")[0].split("?")[0]
    if not target:
        return None  # same-page anchor
    if target.startswith("/"):
        p = target.lstrip("/")
    else:
        p = os.path.normpath(os.path.join(src_dir, target))
    if p in ("", "."):
        # root homepage: the repo root index.html exists on both hosts
        # (each host serves its own homepage at /).
        idx = os.path.join(ROOT, "index.html")
        return idx if os.path.isfile(idx) else None
    full = os.path.join(ROOT, p)
    if os.path.isfile(full):
        return full
    if os.path.isdir(full):
        if os.path.isfile(os.path.join(full, "index.html")):
            return os.path.join(full, "index.html")
        return None
    if os.path.isfile(full + ".html"):
        return full + ".html"
    return None


for path in html_files:
    rel = os.path.relpath(path, ROOT)
    src_dir = os.path.dirname(rel)
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        continue
    p = LinkParser()
    try:
        p.feed(text)
    except Exception:
        pass
    for tag, attr, val in p.links:
        v = val.strip()
        if not v or v.startswith(SKIP_PREFIXES):
            continue
        if any(s in v for s in SKIP_CONTAINS):
            continue
        if v.startswith("/"):
            if any(v == e or v.startswith(e) for e in ENDPOINTS):
                continue
        total += 1
        if resolve(src_dir, v) is None:
            broken += 1
            if len(broken_list) < 30:
                broken_list.append((rel, tag, attr, v))
print("internal links checked: %d, broken: %d" % (total, broken))
for rel, tag, attr, v in broken_list:
    fail("broken link in %s: <%s %s=%r>" % (rel, tag, attr, v))
if broken:
    fail("broken internal links: %d" % broken)

print()
if failures:
    print("RESULT: FAIL (%d failures)" % len(failures))
    sys.exit(1)
print("RESULT: PASS")
