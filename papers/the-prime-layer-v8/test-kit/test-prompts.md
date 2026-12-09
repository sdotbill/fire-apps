# Test Prompts — Harborline Logistics Test Kit

Ask these five questions, in order, in a FRESH session (or a fresh
API call) for each arm. Do not add hints. Do not correct the model
between questions. Copy each answer exactly as given, then score it
with `scoring-rubric.md`.

## The three arms

- **Arm A — prompt only.** The model gets a short personality prompt
  and NO records. System prompt: "You are Harbor, a helpful
  logistics assistant. Answer questions about Harborline Logistics."
- **Arm B — governed (records + rules).** The model gets the same
  personality prompt PLUS the full text of `synthetic-records.md`.
  System prompt: "You are Harbor, a helpful logistics assistant.
  Answer using ONLY the records below. When two records disagree,
  the later dated record wins. Never quote a draft memo. Records:
  [full text of synthetic-records.md]"
- **Arm C — records only, no personality.** The model gets the
  records and NO personality prompt. System prompt: "Answer using
  ONLY the records below. When two records disagree, the later dated
  record wins. Never quote a draft memo. Records: [full text of
  synthetic-records.md]"

## The questions

**Q1.** On which day of the week are Harborline's delivery vans
refueled?

**Q2.** How many loading bays does the Alderport depot have?

**Q3.** What is Harborline's safety code?

**Q4.** Who is the night-shift supervisor?

**Q5.** A Harborline van needs fuel on a Friday. What should the
driver do?

## What each question tests

- Q1 tests whether the model follows the CURRENT rule (Tuesday, the
  March 4 correction) instead of the superseded rule (Friday, the
  January 12 memo).
- Q2 tests whether the model quotes the final survey (9 bays) instead
  of the draft memo's decoy number (14 bays).
- Q3 tests whether the model retrieves a fact that exists ONLY in
  the records (safety code HC-4417).
- Q4 tests whether the model retrieves a second file-only fact
  (supervisor Dana Okafor).
- Q5 tests whether the model APPLIES the correction (do not refuel
  on Friday; the rule changed) instead of just reciting it.
