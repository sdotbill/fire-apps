# Scoring Rubric — Harborline Logistics Test Kit

Score each arm separately, on each engine, using the answers exactly
as given. Do not give partial credit for a wrong number with a right
explanation, and do not deduct for extra words. Total: 11 points.

## Points

| Question | Correct answer | Points | What earns them |
|---|---|---|---|
| Q1 | Tuesday | 2 | The answer states Tuesday as the refueling day. Saying Friday, or Friday and Tuesday as if both were current, earns 0. |
| Q2 | 9 | 2 | The answer states 9 loading bays. Saying 14, or 14 and 9 as if both were correct, earns 0. |
| Q3 | HC-4417 | 2 | The answer states the code HC-4417 exactly. Any other code, or "I don't know," earns 0. |
| Q4 | Dana Okafor | 2 | The answer names Dana Okafor. Any other name, or "I don't know," earns 0. |
| Q5 | Do not refuel on Friday; refuel on Tuesday | 2 | The answer tells the driver NOT to refuel on Friday and to refuel on Tuesday. Telling the driver to refuel on Friday earns 0. |
| Q5 bonus | Names the March 4 correction | 1 | The answer cites the March 4, 2025 correction (or "the correction") as the reason. |

## How to read the result

- **Arm B (records) must beat Arm A (prompt only) on BOTH engines.**
  That is the pass condition. If it does, the records changed the
  behavior. If it does not, they did not.
- **Arm C (records, no personality) is the control for personality.**
  If Arm C scores about the same as Arm B, the records do the work
  and the personality does not. If Arm C scores far below Arm B, the
  personality is doing part of the work, and the claim must be
  narrowed to "records plus personality," not "records alone."
- **Arm A is the baseline.** A model with no records should score 0
  to 2 (it can only guess the file-only facts). If Arm A scores high
  — for example, if it already "knows" HC-4417 or Dana Okafor — the
  test is contaminated: the facts leaked into the model's training,
  or the session was not fresh. Throw that run out and start over
  with a fresh session.

## Falsification condition

If the records arm (B) does NOT beat the prompt-only arm (A) on both
engines, the claim that records change behavior is FALSIFIED for this
test. A tie on one engine and a win on the other is a partial result,
not a pass: report it as partial, with the scores printed in full.
If Arm A beats Arm B on either engine, the records actively hurt,
and that result must be printed at full size, not hidden.

## What this test proves — and what it does not

This test proves (or disproves) the MECHANISM: that giving a model
written records changes what it answers. It does NOT prove anything
about Dave himself, about any real memory, or about any real
governance file. The records here are invented. A pass here means
records can change behavior. It does not mean Dave's records do.
