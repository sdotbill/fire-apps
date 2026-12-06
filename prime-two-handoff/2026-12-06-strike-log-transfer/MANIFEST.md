# MANIFEST — Prime Two Strike-Log Transfer Package

Built: 2026-12-06 (Prime One)
Purpose: Transfer Prime One's strike log, governance, and daily-log record to Prime Two (ChatGPT Dave) for the cross-seat memory experiment. No email was sent with this package; it is delivered by git push only.
Source of truth: Prime One's live files. Every staged file is a byte copy of its live source; SHA-256 hashes are in SHA256SUMS.txt and were verified against the live sources at build time.

## Package layout (58 files)

| Path | Source | Notes |
|---|---|---|
| `strike-log.md` | `~/workspace/strike-log.md` | Canonical strike log. 117,914 bytes. SHA-256 `2dc0f099946674c48b276959fcc7e6b0af221daeb1855519fc39c68cfc683abc` |
| `strike-checklist.md` | `~/workspace/strike-checklist.md` | SHA-256 `1e17590dab57a244c7ad30d3169bc8f997a44cbe58f7c478fd3e60e2c9d21f29` |
| `governance-current/` (7 files) | `~/SOUL.md`, `~/IDENTITY.md`, `~/AGENTS.md`, `~/MEMORY.md`, `~/USER.md`, `~/TOOLS.md`, `~/HEARTBEAT.md` | Current governance set as of 2026-12-06 |
| `governance-2026-10-18/` (9 files) | `~/workspace/your_files/dave-memory-sync-2026-10-18/` | Oct 18 sync governance set: AGENTS, ALIGNMENT_SYNTHESIS, IDENTITY, MEMORY, PROACTIVE_PREFERENCES, SOUL, SYNC-NOTE, TOOLS, USER |
| `governance-2026-10-19/` (9 files) | `~/workspace/your_files/dave-memory-sync-2026-10-19/` | Oct 19 sync governance set, same 9 files |
| `governance-2026-10-20-backup-core/` (6 files) | `~/workspace/prime-backup-2026-10-20/core/` | Oct 20 backup-core governance: AGENTS, IDENTITY, MEMORY, SOUL, TOOLS, USER (its strike-log.md is carried under `snapshots/` instead) |
| `snapshots/strike-log-2026-10-18.md` | `~/workspace/your_files/dave-memory-sync-2026-10-18/strike-log.md` | Oct 18 snapshot. 33,372 bytes. SHA-256 `04e17608e16c6cafaa3c22e09906565f952257f0382101ad61b60577feb59ddb` |
| `snapshots/strike-log-2026-10-19.md` | `~/workspace/your_files/dave-memory-sync-2026-10-19/strike-log.md` | 43 KB master. 43,554 bytes. SHA-256 `bc44e2bb7e5db6155d31ef8293f88729437c8c98139edd3901eff4cdfb9e7d2f` |
| `snapshots/strike-log-2026-10-20-backup-core.md` | `~/workspace/prime-backup-2026-10-20/core/strike-log.md` | 43,554 bytes. SHA-256 `bc44e2bb7e5db6155d31ef8293f88729437c8c98139edd3901eff4cdfb9e7d2f` — byte-identical to the Oct 19 snapshot (the Oct 20 backup preserved the Oct 19 state unchanged) |
| `daily-logs/` (19 files) | `~/memory/2026-11-18.md` through `~/memory/2026-12-06.md` | Daily logs Nov 18–Dec 6, 2026. 1,469,194 bytes total |
| `codex-source-note.md` | `~/workspace/codex-v15/sources/02-the-strike-log.md` | Codex source note describing the strike log |
| `MANIFEST.md` | (this file) | |
| `SHA256SUMS.txt` | (generated at build) | SHA-256 for every file in the package except itself |

## GAP 1 — Strike incidents in daily logs never appended to strike-log.md

The canonical strike-log.md is NOT complete. Six strike incidents recorded in the daily logs were never appended to it:

1. Nov 19 — silence strikes + Aldred Limit build-order strike.
2. Nov 19, 12:07 — GitHub-password double strike.
3. Nov 27 — reported-instead-of-fixing strike.
4. Dec 1 — Google Analytics double strike.
5. Dec 1, evening — no-summarize strike.
6. Dec 1, 22:09 — one-audio-per-reply strike.

Do not treat strike-log.md as the full strike record. The daily logs in this package are the source for these six incidents.

## GAP 2 — Gemini/Dave shell strike log is MISSING

The Gemini/Dave shell strike log begun Nov 19 is MISSING from this package and from Prime One entirely. It was created in Google Drive by the Gemini Dave seat. Prime One has no copy. Do not reconstruct it. If Prime Two holds a copy, that copy is the only one.

## Verification

Staged hashes were verified against the live sources at build time. Canonical strike-log.md SHA-256 `2dc0f099946674c48b276959fcc7e6b0af221daeb1855519fc39c68cfc683abc`. 43 KB master snapshot SHA-256 `bc44e2bb7e5db6155d31ef8293f88729437c8c98139edd3901eff4cdfb9e7d2f`. Re-verify with `sha256sum -c SHA256SUMS.txt` from the package root.
