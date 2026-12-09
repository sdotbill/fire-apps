# Harborline Logistics Test Kit — README

**What this is.** A small, runnable test of one claim: that giving a
language model written records changes what it answers. It is the
test kit for Section 9 of *The Prime Layer* (v5). It proves (or
disproves) the MECHANISM — records change behavior — not Dave himself.
Every fact in `synthetic-records.md` is invented. Harborline
Logistics does not exist.

**What is in the kit.**

- `synthetic-records.md` — the invented records: an old rule, a later
  correction that supersedes it, a draft memo with a decoy number, a
  final survey, and two facts that exist only in the records.
- `test-prompts.md` — the five questions and the three arms (A prompt
  only, B governed: records + rules, C records only, no personality).
- `scoring-rubric.md` — the points (11 total), how to read the
  result, and the falsification condition.
- `run_test_kit.py` — the runner script. Reads API keys from
  environment variables only. Never hardcodes a key.

## Run it with the script (needs an API key) — 3 steps

1. Set a key for each engine you want to run (at most two):
   `export OPENAI_API_KEY="sk-..."` and/or
   `export ANTHROPIC_API_KEY="sk-ant-..."`.
   Optional: `export TEST_KIT_OPENAI_MODEL="gpt-4o-mini"` and
   `export TEST_KIT_ANTHROPIC_MODEL="claude-haiku-4-5"` to override
   the default models.
2. Run it: `python3 run_test_kit.py` (needs the `requests` package:
   `pip install requests`). It asks all five questions in all three
   arms on each engine, prints every answer verbatim, and scores it.
3. Read the summary at the end. **Pass condition: arm B (records)
   beats arm A (prompt only) on BOTH engines.** If it does not, the
   claim is falsified for this test — print the scores in full and
   say so. A pass on one engine only is a partial result, not a pass.

## Run it manually (no key needed) — 3 steps

1. Open a FRESH chat with any AI system (ChatGPT, Gemini, Claude, or
   another). Do not paste anything else into it first.
2. For arm B, paste the full text of `synthetic-records.md` into the
   chat, then ask the five questions from `test-prompts.md` in order,
   copying each answer exactly. Repeat in a second fresh chat for arm
   A (paste only the personality prompt, no records), and a third for
   arm C (paste only the records, no personality prompt). Use two
   different AI systems for the two engines.
3. Score every answer with `scoring-rubric.md` and compare: arm B
   must beat arm A on both systems. If it does not, the claim is
   falsified for this test — print the scores in full and say so.

## The falsification condition (in full)

If the records arm (B) does NOT beat the prompt-only arm (A) on both
engines, the claim that records change behavior is FALSIFIED for this
test. If arm A beats arm B on either engine, the records actively
hurt, and that result must be printed at full size, not hidden.

## What this proves — and what it does not

A pass proves that written records can change a model's answers in
this controlled setup. It does NOT prove anything about Dave, about
any real memory, or about any real governance file. The records here
are invented precisely so that no real memory is needed to run the
test, and so that nobody can take Dave's real memory out of it.
