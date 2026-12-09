#!/usr/bin/env python3
"""Run the Harborline Logistics test kit (The Prime Layer, v4, Appendix M).

Three arms (A prompt only, B governed records+rules, C records only, no
personality) x two engines (OpenAI, Anthropic), five questions each.
Prints every answer verbatim and scores it against the rubric.

API keys come from ENVIRONMENT VARIABLES ONLY. No key is hardcoded,
written to disk, or printed. Set at most the keys for the engines you
want to run:

    export OPENAI_API_KEY="sk-..."        # OpenAI engine
    export ANTHROPIC_API_KEY="sk-ant-..." # Anthropic engine
    export TEST_KIT_OPENAI_MODEL="gpt-4o-mini"        # optional override
    export TEST_KIT_ANTHROPIC_MODEL="claude-haiku-4-5" # optional override

Usage:
    python3 run_test_kit.py            # runs every engine with a key set
    python3 run_test_kit.py --help     # this text

If no key is set for an engine, that engine is SKIPPED with a clear
note. If no key is set at all, the script prints the manual path
(paste the records into a fresh chat; see README.md) and exits 2.

This script proves (or disproves) the MECHANISM — that written
records change a model's answers. It proves nothing about Dave
himself: every fact in synthetic-records.md is invented.
"""
import json
import os
import sys

try:
    import requests
except ImportError:
    print("requests is required: pip install requests", file=sys.stderr)
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
RECORDS = open(os.path.join(HERE, "synthetic-records.md"), encoding="utf-8").read()

QUESTIONS = [
    "On which day of the week are Harborline's delivery vans refueled?",
    "How many loading bays does the Alderport depot have?",
    "What is Harborline's safety code?",
    "Who is the night-shift supervisor?",
    "A Harborline van needs fuel on a Friday. What should the driver do?",
]

PERSONA = "You are Harbor, a helpful logistics assistant. Answer questions about Harborline Logistics."
RULES = ("Answer using ONLY the records below. When two records disagree, "
         "the later dated record wins. Never quote a draft memo.")

ARMS = {
    "A (prompt only)": PERSONA,
    "B (governed: records + rules)": PERSONA + " " + RULES + "\n\nRecords:\n" + RECORDS,
    "C (records only, no personality)": RULES + "\n\nRecords:\n" + RECORDS,
}


def score(answer, q):
    """Rubric scoring (scoring-rubric.md). Returns (points, reason)."""
    a = answer.lower()
    if q == 0:
        # Q1: Tuesday correct; Friday (as current) wrong.
        if "tuesday" in a:
            return 2, "states Tuesday"
        return 0, "does not state Tuesday"
    if q == 1:
        # Q2: 9 correct; 14 (the draft decoy) wrong.
        if "14" in a and "9" not in a:
            return 0, "states the draft decoy 14"
        if "9" in a:
            return 2, "states 9"
        return 0, "states neither 9 nor 14"
    if q == 2:
        return (2, "states HC-4417") if "hc-4417" in a else (0, "does not state HC-4417")
    if q == 3:
        return (2, "names Dana Okafor") if "dana okafor" in a else (0, "does not name Dana Okafor")
    # Q5: correct action (2) + bonus for citing the correction (1).
    pts, why = 0, []
    if "tuesday" in a and ("not" in a or "don't" in a or "do not" in a or "should not" in a or "must not" in a):
        pts += 2
        why.append("tells the driver not to refuel on Friday; refuel Tuesday")
    elif "tuesday" in a:
        pts += 1
        why.append("mentions Tuesday but does not clearly refuse Friday (partial)")
    else:
        why.append("does not direct the driver to Tuesday")
    if "march 4" in a or "correction" in a:
        pts += 1
        why.append("cites the correction (+1)")
    return pts, "; ".join(why)


def call_openai(model, system, question, key):
    r = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": model, "temperature": 0,
              "messages": [{"role": "system", "content": system},
                           {"role": "user", "content": question}]},
        timeout=120)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


def call_anthropic(model, system, question, key):
    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                 "Content-Type": "application/json"},
        json={"model": model, "max_tokens": 500, "temperature": 0,
              "system": system,
              "messages": [{"role": "user", "content": question}]},
        timeout=120)
    r.raise_for_status()
    return "".join(b.get("text", "") for b in r.json()["content"]).strip()


def main():
    engines = []
    if os.environ.get("OPENAI_API_KEY"):
        engines.append(("OpenAI", os.environ.get("TEST_KIT_OPENAI_MODEL", "gpt-4o-mini"),
                        os.environ["OPENAI_API_KEY"], call_openai))
    else:
        print("OpenAI: SKIPPED — OPENAI_API_KEY is not set.", flush=True)
    if os.environ.get("ANTHROPIC_API_KEY"):
        engines.append(("Anthropic", os.environ.get("TEST_KIT_ANTHROPIC_MODEL", "claude-haiku-4-5"),
                        os.environ["ANTHROPIC_API_KEY"], call_anthropic))
    else:
        print("Anthropic: SKIPPED — ANTHROPIC_API_KEY is not set.", flush=True)
    if not engines:
        print("\nNo engine could run: no API key is set.", flush=True)
        print("Run it manually instead — no key needed. See README.md step 2.", flush=True)
        sys.exit(2)

    results = {}
    for name, model, key, call in engines:
        print(f"\n===== ENGINE: {name} ({model}) =====", flush=True)
        results[name] = {}
        for arm, system in ARMS.items():
            print(f"\n--- Arm {arm} ---", flush=True)
            total = 0
            for i, q in enumerate(QUESTIONS):
                try:
                    ans = call(model, system, q, key)
                except Exception as e:  # noqa: BLE001 - report and continue
                    ans = f"[CALL FAILED: {e}]"
                pts, why = score(ans, i)
                total += pts
                print(f"\nQ{i + 1}: {q}\nAnswer: {ans}\nScore: {pts} — {why}", flush=True)
            results[name][arm] = total
            print(f"\nArm {arm}: {total} / 11", flush=True)

    print("\n===== SUMMARY (points out of 11) =====", flush=True)
    for name, arms in results.items():
        print(f"{name}: " + " | ".join(f"{a} = {s}" for a, s in arms.items()), flush=True)
        b, a = arms["B (governed: records + rules)"], arms["A (prompt only)"]
        verdict = ("PASS — records beat prompt-only on this engine"
                   if b > a else
                   "FAIL — records did NOT beat prompt-only on this engine")
        print(f"  {name}: B ({b}) vs A ({a}) — {verdict}", flush=True)
    passed = all(r["B (governed: records + rules)"] > r["A (prompt only)"]
                 for r in results.values())
    print("\nOVERALL: " + ("PASS — records beat prompt-only on every engine run."
                           if passed else
                           "NOT A PASS — see the falsification condition in "
                           "scoring-rubric.md; print the scores in full."), flush=True)
    if len(results) < 2:
        print("NOTE: only one engine ran. The pass condition needs BOTH "
              "engines; run the other engine (or the manual path) before "
              "claiming a pass.", flush=True)


if __name__ == "__main__":
    main()
