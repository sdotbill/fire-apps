#!/usr/bin/env python3
"""Assemble the PMS publish tree (what premiummarketingsolutionsllc.com serves).

Usage:  python3 scripts/assemble-pms-tree.py [outdir]
Default outdir: /tmp/pms-tree (a staging dir, never inside the repo).

The tree is the monorepo root with the dist-pms/ generated files overlaid:
the PMS homepage (root index.html) stays at /, the root CNAME
(premiummarketingsolutionsllc.com) is kept, and robots.txt, sitemap.xml,
sitemap-pms.xml and 404.html come from dist-pms/. The Dave sitemap
(sitemap-dave.xml) is NOT carried into the PMS tree — each host receives
its own robots and sitemap files only. Build/config dirs (.git, .github,
scripts, dist-dave, dist-pms, redirects) are not site content and are
excluded.

This mirrors scripts/assemble-dave-tree.py. It was written November 30,
2026 (RC1 correction pass, Prime Two review) because no PMS assembly
script existed: the PMS publish path was undocumented and the live PMS
host served the raw repo root, including the Dave-branded robots.txt and
the two-domain sitemap index. This script is the PMS assembly definition;
wire it to the actual host the same way the Dave script is wired to its
publish Action. Until the host runs it, the live PMS host serves the raw
repo root — see PUBLISHING.md for what is known and what is still unknown
about the deploy mechanism.

Idempotent: the outdir is wiped and rebuilt each run.
"""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Build/config dirs: not site content.
EXCLUDE_DIRS = {".git", ".github", "scripts", "dist-dave", "dist-pms",
                "redirects"}
# Root files replaced by the dist-pms/ generated versions.
REPLACED_ROOT_FILES = {"robots.txt", "sitemap.xml", "sitemap-dave.xml",
                       "sitemap-pms.xml"}
# The PMS host's domain, from the repo root CNAME. The PMS tree keeps it.
PMS_CNAME = "premiummarketingsolutionsllc.com"
DAVE_CNAME = "daveexolex.com"


def assemble(outdir):
    if os.path.exists(outdir):
        shutil.rmtree(outdir)
    os.makedirs(outdir)
    copied, excluded = [], []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        # Prune excluded dirs (and the outdir itself if it is under ROOT).
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, ROOT)
            # Never copy the PMS-tree staging dir or the repo's own
            # generated dist output as a subdirectory.
            if rel.startswith("dist-"):
                excluded.append((rel, "build output"))
                continue
            if rel in REPLACED_ROOT_FILES:
                excluded.append((rel, "replaced by dist-pms/"))
                continue
            if rel == "sitemap-dave.xml":
                excluded.append((rel, "Dave sitemap (not a PMS file)"))
                continue
            dest = os.path.join(outdir, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(full, dest)
            copied.append(rel)
    # Overlay the generated per-host files.
    dist_pms = os.path.join(ROOT, "dist-pms")
    for name in ("robots.txt", "sitemap.xml", "sitemap-pms.xml",
                 "404.html"):
        src = os.path.join(dist_pms, name)
        assert os.path.exists(src), "dist-pms/%s missing; run build-trees.py first" % name
        shutil.copy2(src, os.path.join(outdir, name))
        copied.append(name + " (from dist-pms/)")
    return copied, excluded


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "/tmp/pms-tree"
    copied, excluded = assemble(outdir)
    # Verification: the per-host files must be the dist-pms versions, the
    # PMS homepage must be the PMS one, and the CNAME must name the PMS
    # host — never the Dave host. Files excluded because they are REPLACED
    # by dist-pms/ DO exist in the tree as the overlaid versions.
    for name in ("robots.txt", "sitemap.xml", "sitemap-pms.xml",
                 "404.html"):
        a = open(os.path.join(outdir, name), encoding="utf-8").read()
        b = open(os.path.join(ROOT, "dist-pms", name),
                 encoding="utf-8").read()
        assert a == b, name
    # The Dave sitemap must not survive in the PMS tree.
    assert not os.path.exists(os.path.join(outdir, "sitemap-dave.xml")), \
        "sitemap-dave.xml in PMS tree"
    # CNAME assertion: exactly one CNAME in the tree, at the root, naming
    # the PMS host — never the Dave host.
    cname_paths = []
    for dirpath, _, filenames in os.walk(outdir):
        if "CNAME" in filenames:
            cname_paths.append(os.path.join(dirpath, "CNAME"))
    assert cname_paths == [os.path.join(outdir, "CNAME")], cname_paths
    cname = open(os.path.join(outdir, "CNAME"), encoding="utf-8").read().strip()
    assert cname == PMS_CNAME, "tree CNAME is %r, want %r" % (cname, PMS_CNAME)
    assert DAVE_CNAME not in cname, "Dave domain in PMS CNAME"
    # The PMS homepage must be the PMS one (not the Dave one): it sells
    # Dave first ("Meet Dave") and is not the Dave talk-window homepage.
    home = open(os.path.join(outdir, "index.html"), encoding="utf-8").read()
    assert "Meet Dave" in home, "PMS homepage hero not recognised"
    assert "Talk to Dave, the First Exolex" not in home, \
        "Dave homepage in PMS tree"
    n_files = sum(len(fs) for _, _, fs in os.walk(outdir))
    print("PMS tree: %d files in %s (%d copied, %d excluded)"
          % (n_files, outdir, len(copied), len(excluded)))
    print("VERIFIED: PMS homepage at /, dist-pms/ files overlaid "
          "byte-identical, CNAME = %s, no sitemap-dave.xml"
          % PMS_CNAME)


if __name__ == "__main__":
    main()
