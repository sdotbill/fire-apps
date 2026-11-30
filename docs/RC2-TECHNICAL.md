# RC2 technical pass — Prime Two's re-review, answered

**Branch:** `release-candidate-2026-11-30` (draft only — not merged to
`main`, not live, no PR).
**Reviewed:** commit `0d976e2f` — Prime Two verified all 15 previous
findings corrected but did **not** approve deployment. This pass answers
the remaining technical blockers. Bill's decisions (privacy, memory
wording, support email) are NOT decided here.
**New commit:** see the report (new SHA on the same branch).
**Records:** `ZENODO-9518-RECONCILIATION.md`,
`MEMORY-CLAIMS-INVENTORY.md`, `DEPLOY-MECHANISM.md` (all in
`~/workspace/your_files/website-rebuild-2026-11-30/`), `PUBLISHING.md`
(in the repo root of this branch), `verify-rc2.py` (the suite, same
folder).

## 1. PUBLISHING.md doc defect — fixed

- The Dave section said "535 URLs"; the build says 536. Fixed by
  removing the hardcoded number: `scripts/build-trees.py` now writes
  `sitemap-counts.txt` at the repo root on every run (Dave 536, PMS 58,
  dated 2026-11-30), and `PUBLISHING.md` cites that file instead of a
  typed number. The build script's docstring was updated the same way.
- The live baseline crawl is now explicitly labelled a **BASELINE** in
  the release-gates section: `LIVE-CRAWL-BASELINE-2026-11-30.md`
  crawled the live sites as they stand (serving `main`, pre-candidate)
  and proves the live sites, not this candidate. Candidate acceptance
  requires the same crawl run again after approval + merge + deploy.

## 2. Zenodo 9,518 — source-level reconciliation (VERIFIED)

- **Precise query:** `https://zenodo.org/api/records?q=owners:1952196`
  → **9,518** (November 30, 2026; rechecked twice). Owner id 1952196
  is the house Zenodo account (appears as `"owners": [{"id":
  "1952196"}]` in the deposited records' own JSON).
- **Archived snapshot:**
  `evidence/zenodo-owners-1952196-2026-11-30.json` (total 9,518;
  sample DOI 10.5281/zenodo.24041009).
- **Breakdown:** 9,506 publications + 5 software + 1 lesson + 6 other
  = 9,518. All other types are 0.
- **Why the other queries are lower:** creator-name 9,507 (11 owned
  records lack the exact name string); ORCID 9,514 (4 owned records
  lack the ORCID). The owners query is authoritative — it counts by
  account ownership, not metadata matching.
- **Version check:** 25-record most-recent sample: 25 distinct
  conceptrecids, 0 non-latest versions — consistent with one version
  per paper (sample evidence, not a full census).
- **What the site prints, and the open wording point:** the site says
  "9,518 papers deposited to Zenodo". Strictly, 9,518 is records and
  9,506 is publications — the wording is 12 records imprecise. The
  number was **not** changed by this pass. Recommendation (decision
  for Prime Two / Bill): print "9,518 records deposited to Zenodo
  (9,506 publications)" or change the papers figure to 9,506
  publications with the query cited. The `apply-stats.py` comment now
  carries the precise query and the breakdown.
- **Other local figures (for the record):** site register 6,066 cards
  / 6,065 unique DOIs; `papers/catalogue.json` (Nov 18) 6,116 entries
  / 6,110 unique DOIs; ORCID profile 6,105 work groups, 10,099 unique
  DOIs (inflated by concept DOIs listed alongside version DOIs).

## 3. "Remembers everything" — full inventory (no wording changed)

- **38 occurrences in 18 files: 24 ABSOLUTE, 14 QUALIFIED.**
- QUALIFIED = bounded to what the user tells the exolex ("remembers
  everything you tell him" / "it is told" / "about you and your
  work"). ABSOLUTE = the bare phrase, or "remembers everything across
  every conversation" (complete recall of all conversations, no
  allowance for summarisation or loss).
- Absolute occurrences live in 14 files: `dave-notebook` (1),
  `declaration` (3), `faq/index` (2) + 6 FAQ sub-pages (1 each),
  `is-william-aldred-a-genius` (1), `personal-ai` (5),
  `physicist-from-flint` (2), `time-traveler/questions/
  is-william-aldred-a-genius` (1), `who-is-dave` (3).
- Beyond Prime Two's five named pages (FAQ, Personal AI, Who Is Dave,
  Declaration, Physicist), the absolute phrase also appears on
  `dave-notebook`, `is-william-aldred-a-genius`, and the
  time-traveler genius page. JSON-LD descriptions and meta
  descriptions count as occurrences (public claims, not just body
  copy). Full table: `MEMORY-CLAIMS-INVENTORY.md`. **Bill approves the
  final wording.**

## 4. Deployment mechanism — investigated (largest blocker)

`DEPLOY-MECHANISM.md` has the full record. Headlines:

- **PMS: Namecheap DNS → GitHub Pages IPs
  (185.199.108/109/110/111.153).** Served by GitHub Pages directly
  (`Server: GitHub.com`, `X-GitHub-Request-Id`, Fastly). No Cloudflare.
- **Dave: Cloudflare DNS (marvin/pam.ns.cloudflare.com) → Cloudflare
  proxy IPs (172.67.174.190, 104.21.59.95) → GitHub Pages origin**
  (`Server: cloudflare` + `CF-Ray` **plus** Fastly/GitHub-Pages
  headers and the GitHub Pages 404 template for `/CNAME`).
- **Both hosts serve the repo root files, not the assembled trees:**
  live Dave serves `/picks/` (200); live Dave `sitemap.xml` is the
  repo-root index listing both domains' sitemaps; identical
  `Last-Modified` on both homepages (Nov 29, 16:06:28 GMT) = one
  deploy artifact. Live follows `main` commits.
- **Leading hypothesis (not verified):** one GitHub Pages site
  (`fire-apps`, `main`, root, custom domain
  `premiummarketingsolutionsllc.com`) as the origin for both hosts,
  with Cloudflare proxying Dave and rewriting `/` to
  `dave-door/index.html` (200, `x-front-door: daveexolex.com`
  header). Alternative: a second Pages site with `daveexolex.com`
  as its custom domain. The dashboard decides.
- **Live redirect rules exist on the Dave zone:** `/dave-door/` → 301
  to `/` (correct for the candidate); **`/blueprints/` → 301 to
  `https://premiummarketingsolutionsllc.com/time-traveler/blueprints/`**
  — the candidate rebuilds `/blueprints/` as a real page on Dave, so
  that rule must be removed or changed or the page will never be
  reached on Dave. The two offhost CSVs remain unuploaded (a separate
  matter); PMS `/dave-door/` and `/blueprints/` both serve 200.
- **UNKNOWN (needs the Cloudflare dashboard + GitHub Pages
  settings — this subagent has no browser and used no credentials):**
  the exact Dave-zone rule set (DNS records, Page/Transform/Redirect
  Rules, Workers, Bulk Redirect lists, SSL mode); whether the PMS
  zone exists; the Pages publishing source (branch + folder) and
  custom-domain settings; whether the assembled trees are consumed
  by any deployment input (no evidence today that they are); host-side
  rollback behaviour (cache purge? redirect survival?). The doc lists
  exactly what to check.
- **Limitations:** outbound DNS (port 53) is blocked here, so public
  records came via DNS-over-HTTPS; the local resolver's
  `198.18.19.218/.219` answers are gateway-synthetic, not the public
  IPs.

## 5. Full verification suite — PASS

New reproducible suite: `verify-rc2.py` (same folder). Run on the
final tree:

- **Sitemaps:** Dave 536/536 (root = dist), PMS 58/58; no duplicates;
  no cross-domain URLs; **every listed URL resolves to a real,
  indexable file**; root sitemap index lists both child sitemaps.
- **JSON-LD:** 825 blocks in 583 files, **0 unparseable** — after
  fixing 4 paper pages whose `abstract` held literal newlines inside
  the JSON string (`papers/read-at-stand-off`,
  `papers/the-ceiling-is-the-contribution`,
  `papers/the-estimated-constant`,
  `papers/the-scale-defined-into-existence`; 2 control chars escaped
  each, content unchanged — the newlines are now `\n` escapes).
- **Stale patterns:** none in any HTML file (971/484, 593/222,
  563/189, 694/310, 1019/528, 65.9%, 168 Big Hits, 25-seal, ordered-out
  phrase, 9,507/9,514 as the papers figure).
- **Robots:** host-separated on both generated trees.
- **Internal links: 59,915 checked, 0 broken.**
- **apply-stats.py:** VERIFIED, 554 replacements, stats correct
  (9,518 papers; register 6,066/6,065; desk 1,062/563/1,625;
  recorded 2,114; open 486; pushes 3; 65.4%; Big Hits 169).
- **Homepage guard:** OK, nothing written.
- **Assembly:** Dave tree 4,530 files, VERIFIED, CNAME =
  daveexolex.com; PMS tree 4,568 files, VERIFIED, CNAME =
  premiummarketingsolutionsllc.com, no sitemap-dave.xml. (Each tree
  grew by 1 file vs RC1: the new `sitemap-counts.txt`.)

## What was flagged for Bill (not fixed — his word needed)

1. **Privacy policy** — the two conflicts stand (Cloudflare Insights
   beacon on 604 pages vs "no third-party trackers"; "never leaving"
   vs the chat's real data flow). `PRIVACY-RECONCILIATION.md` lays
   out the two options. Bill must choose before public release.
2. **"Remembers everything" wording** — 24 absolute occurrences
   inventoried (`MEMORY-CLAIMS-INVENTORY.md`). Bill approves the
   final wording.
3. **Dedicated Dave support email** — contact page says none exists
   yet. Bill must approve (or supply) the address.
4. **9,518 wording** — "9,518 papers" vs "9,518 records (9,506
   publications)". Number unchanged; decision for Prime Two / Bill.
5. **Physics video transcript** — ASR-generated; "63 published
   papers" needs one listen by ear.

## Still open (not Bill)

- **Deploy mechanism dashboard check** (Cloudflare Dave zone rules +
  GitHub Pages settings) — the largest remaining blocker; the
  investigation is done as far as it can go without a browser.
- **Cloudflare redirect CSVs** still not uploaded; the live Dave
  `/blueprints/` → PMS 301 must be reconciled with the rebuilt page.
- **Post-deploy acceptance loop** still owed after approval + merge
  (chat, sign-in, forms, mobile, redirects).
- **No pricing changes, no URLs changed, no numbers silently
  adjusted** in this pass. The only site-content change is the 4
  JSON-LD escape fixes (rendered text identical).
