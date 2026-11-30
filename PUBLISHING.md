# Publishing — how the two sites go live

**Status: November 30, 2026 (RC1 correction pass).** This document states
what is known about the deploy mechanism and what is still unknown. It
does not invent a mechanism.

## The source repository

- Repository: `sdotbill/fire-apps` on GitHub. Branch `main` is the live
  source. This release candidate lives on branch
  `release-candidate-2026-11-30` — draft only, not merged, not live.
- Pushes go through shell git only (`/usr/bin/git.real push origin
  <branch>`). The GitHub connector throws an approval card at the owner
  and must not be used for pushes.

## What the live hosts serve today

Both live domains serve the **repository root files**, not the assembled
trees below. The only difference between the hosts is the homepage:
`daveexolex.com/` serves `dave-door/index.html`; `premiummarketingsolutionsllc.com/`
serves the root `index.html`. Every other path serves identical repo
files on both hosts. That is verified live (November 30, 2026), not
assumed.

**The deploy mechanism is undocumented.** The repo contains no deploy
automation (no Actions workflows, no Wrangler/Pages configuration), and
the publish Action named in `scripts/assemble-dave-tree.py` pushes to
the `sdotbill/daveexolex` repository, which does not exist (404). Live
deploys do follow `main` commits, so a pipeline exists outside the repo
— its exact shape (host, trigger, build command, output directory) is
**unknown**. Until it is documented, the assembled trees below are the
*definition* of what each host should serve, not a description of what
it does serve. Do not claim a deploy is wired until the host side is
verified.

## The two publish trees (the definition)

Each tree is assembled from the repo root by a script, and each script
verifies itself (fail-loud) before it prints VERIFIED.

### Dave — `daveexolex.com`

- Script: `scripts/assemble-dave-tree.py [outdir]`
  (default outdir `/tmp/dave-tree` — a staging dir, never inside the repo;
  on this machine `/tmp` is a 512 MB tmpfs, so pass a workspace staging
  dir explicitly).
- The tree is the repo root **minus** the PMS-only paths (`picks/`,
  `record/`, `contact/`, `notebook/`, `what-we-do/`, `dave-for-business/`,
  `predictions.html`, `the-bridge.html`), with the Dave homepage
  (`dave-door/index.html`) at `/` and the `dist-dave/` generated files
  (robots.txt, sitemap.xml, sitemap-dave.xml, 404.html) overlaid.
- **CNAME:** the tree's CNAME is written explicitly as `daveexolex.com`.
  The repo root CNAME names the PMS host and is never copied into the
  Dave tree. The script asserts exactly one CNAME exists in the tree,
  at the root, naming the Dave host.
- Sitemap: Dave 535 URLs (verified November 30, 2026, after the
  re-run — see below). Robots points only to the Dave sitemap index.

### PMS — `premiummarketingsolutionsllc.com`

- Script: `scripts/assemble-pms-tree.py [outdir]` (written November 30,
  2026 — no PMS assembly script existed before this pass).
- The tree is the repo root with the `dist-pms/` generated files
  (robots.txt, sitemap.xml, sitemap-pms.xml, 404.html) overlaid. The
  PMS homepage (root `index.html`) stays at `/`. The Dave sitemap
  (`sitemap-dave.xml`) is **not** carried into the PMS tree — each host
  receives its own robots and sitemap files only. Build/config dirs
  (`.git`, `.github`, `scripts`, `dist-dave`, `dist-pms`, `redirects`)
  are excluded.
- **CNAME:** the tree keeps the repo root CNAME,
  `premiummarketingsolutionsllc.com`. The script asserts exactly one
  CNAME exists in the tree, at the root, naming the PMS host.
- Sitemap: PMS 58 URLs. Robots points only to the PMS sitemap index.

### Generated files (shared)

- Script: `scripts/build-trees.py` — regenerates `dist-dave/` and
  `dist-pms/` (robots.txt, sitemap.xml, child sitemap, 404.html each)
  from the repo content. Run it **after** the final content changes,
  never before. It prints the current sitemap counts on every run and
  verifies XML validity, unique locs, no shared URL, robots naming only
  their own host, and the 404 titles/H1s.
- `scripts/apply-stats.py` — applies `data/stats.json` to every page
  that displays statistics (record, picks, both homepages, Get Dave,
  physics). It enforces the statistics arithmetic and a 2-day
  staleness limit, fail-loud, before touching any file.

## Cloudflare redirects — NOT live

`redirects/` holds two Bulk Redirect CSVs, ready to upload but **not
yet uploaded**:

- `offhost-to-pms.csv` → upload to the `daveexolex.com` zone, list
  name `offhost-to-pms`. Dave is already on Cloudflare, so this one
  can go live first.
- `offhost-to-dave.csv` → upload to the `premiummarketingsolutionsllc.com`
  zone, list name `offhost-to-dave`. **BLOCKED until the PMS domain is
  put behind Cloudflare** (Step B: add the domain to the same
  Cloudflare account, then point DNS at it). Do not upload until done.

Do **not** delete the meta-refresh stub pages until the corresponding
Cloudflare 301s are confirmed live — deleting a stub before its 301
fires would 404 the URL instead of 301ing it.

### The /blueprints/ 301 caveat

`/blueprints/` is a stub path (not in any sitemap). `offhost-to-dave.csv`
maps `premiummarketingsolutionsllc.com/blueprints` → 
`https://daveexolex.com/blueprints/` (301). That redirect is in the
not-yet-uploaded CSV, so until the Cloudflare list is uploaded, the PMS
host does **not** redirect `/blueprints/` to Dave — it serves whatever
the repo root gives it. The Dave side now carries the rebuilt, real
`/blueprints/` page; the cross-host redirect is still pending the
Cloudflare upload above.

## Rollback

- Nothing on this branch is merged to `main` and nothing is live.
  Rollback of the candidate is: do not merge. The branch stays as the
  record.
- After a merge to `main` (only on Prime Two's approval, after his
  re-review): rollback is a revert of the merge commit on `main`,
  followed by the host's next deploy of `main`. The host-side rollback
  procedure is part of the undocumented deploy mechanism — document it
  when the mechanism is documented.

## Release gates (Prime Two, November 30, 2026)

1. This branch passes Prime Two's re-review of the corrected tree.
2. The deploy mechanism is documented and demonstrated for both
   domains (source repo, branch, build command, output directory,
   domain configuration, Cloudflare rules, rollback).
3. A live crawl against both actual domains passes after assembly
   (HTTP status + redirect chain for every sitemap URL; canonical +
   robots/indexability; internal + external links; desktop + mobile
   rendered-page checks; form submissions + contact routes; chat,
   account creation, sign-in, memory, voice; Cloudflare cache +
   redirect behaviour; the `/blueprints/` 301 caveat tested).
4. No merge or deployment recommendation until the evidence supports it.
