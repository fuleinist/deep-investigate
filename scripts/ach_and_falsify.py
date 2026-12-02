#!/usr/bin/env python3
"""ACH inconsistency scoring, falsifier audit, and law coverage test.

Deterministic. Standard library only.

Commands:
    python ach_and_falsify.py ach matrix.json
    python ach_and_falsify.py falsify laws.json
    python ach_and_falsify.py coverage rules.json
    python ach_and_falsify.py --self-test

ACH matrix format:
    {
      "hypotheses": ["h1", "h2", "H_null", "H_deception"],
      "evidence": [
        {"id": "E1", "weight": 2, "grades": {"h1": "-", "h2": "+"}},
        {"id": "E2", "weight": 1, "grades": {"h1": "+", "h2": "N"}}
      ]
    }

Cell values: "+" consistent, "-" inconsistent, "N" not applicable.
The score is the weighted count of inconsistent cells. Low score ranks first.

Laws format:
    {"laws": [{"name": "L1", "falsifiers": [
        {"type": "search", "query": "...", "refuting_result": "...",
         "outcome": "passed"}]}]}

Exit codes: 0 pass, 1 failed audit, 2 bad input, 3 missing H_null or H_deception.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Dict, List

REQUIRED_HYPOTHESES = ("H_null", "H_deception")
CELLS = {"+": 0.0, "-": 1.0, "N": 0.0, "n/a": 0.0, "": 0.0}
REQUIRED_FALSIFIER_TYPES = ("search", "quantitative")


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def score_ach(data: dict) -> tuple[int, Dict[str, float]]:
    """Return the exit code and the weighted inconsistency score per hypothesis."""
    hypotheses: List[str] = list(data.get("hypotheses", []))
    if not hypotheses:
        raise ValueError("the matrix has no hypotheses")
    missing = [h for h in REQUIRED_HYPOTHESES if h not in hypotheses]
    scores: Dict[str, float] = {h: 0.0 for h in hypotheses}
    for row in data.get("evidence", []):
        weight = float(row.get("weight", 1))
        if weight <= 0:
            raise ValueError(f"evidence {row.get('id')} has a non-positive weight")
        grades = row.get("grades", {})
        for h in hypotheses:
            value = grades.get(h, "N")
            if value not in CELLS:
                raise ValueError(f"bad cell value {value!r} for {h} in {row.get('id')}")
            scores[h] += weight * CELLS[value]

    ranked = sorted(scores.items(), key=lambda kv: (kv[1], kv[0]))
    best = ranked[0][1]
    print(f"{'hypothesis':<20} {'inconsistency':>14}  verdict")
    for h, score in ranked:
        verdict = "survives" if score == best else "eliminated"
        print(f"{h:<20} {score:>14.2f}  {verdict}")
    if missing:
        print(f"MISSING REQUIRED HYPOTHESES: {', '.join(missing)}")
        return 3, scores
    if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
        print("WARNING: the top hypotheses tie. Gather evidence that separates them.")
    return 0, scores


def audit_falsifiers(data: dict) -> int:
    """Check that each law carries three usable falsifiers."""
    laws = data.get("laws", [])
    if not laws:
        raise ValueError("the file has no laws")
    failed = 0
    for law in laws:
        name = law.get("name", "<unnamed>")
        items = law.get("falsifiers", [])
        problems: List[str] = []
        if len(items) < 3:
            problems.append(f"only {len(items)} falsifiers, three are required")
        kinds = {str(f.get("type", "")).lower() for f in items}
        for need in REQUIRED_FALSIFIER_TYPES:
            if need not in kinds:
                problems.append(f"no {need} falsifier")
        for idx, f in enumerate(items, start=1):
            if not str(f.get("refuting_result", "")).strip():
                problems.append(f"falsifier {idx} has no expected refuting result")
            if f.get("outcome") != "passed":
                problems.append(f"falsifier {idx} outcome is {f.get('outcome')!r}")
        if problems:
            failed += 1
            print(f"REJECT {name}")
            for p in problems:
                print(f"  - {p}")
        else:
            print(f"KEEP   {name} ({len(items)} falsifiers passed)")
    return 1 if failed else 0


def audit_coverage(data: dict) -> int:
    """Keep a rule only when coverage and confidence both clear the thresholds."""
    thresholds = data.get("thresholds", {})
    k_min = float(thresholds.get("k", 0.6))
    p_min = float(thresholds.get("p", 0.7))
    rules = data.get("rules", [])
    if not rules:
        raise ValueError("the file has no rules")
    kept = 0
    for rule in rules:
        k = float(rule.get("coverage_k", 0))
        p = float(rule.get("confidence_p", 0))
        ok = k >= k_min and p >= p_min
        kept += int(ok)
        verdict = "KEEP" if ok else "DROP"
        print(f"{verdict:<5} {rule.get('name', '<unnamed>'):<28} k={k:.2f} p={p:.2f}")
    print(f"\nthresholds k>={k_min:.2f} p>={p_min:.2f}  kept {kept}/{len(rules)}")
    return 0


def self_test() -> int:
    good = {
        "hypotheses": ["h1", "h2", "H_null", "H_deception"],
        "evidence": [
            {"id": "E1", "weight": 2, "grades": {"h1": "-", "h2": "+"}},
            {"id": "E2", "weight": 1, "grades": {"h1": "+", "h2": "-"}},
        ],
    }
    code, scores = score_ach(good)
    assert code == 0, code
    assert scores["h1"] == 2.0 and scores["h2"] == 1.0, scores
    assert scores["h2"] < scores["h1"]
    assert scores["H_null"] == 0.0, "an unscored hypothesis must stay at zero"

    bad = {"hypotheses": ["h1"], "evidence": [{"id": "E1", "grades": {"h1": "-"}}]}
    code, _ = score_ach(bad)
    assert code == 3, code

    law_ok = {
        "laws": [
            {
                "name": "L1",
                "falsifiers": [
                    {
                        "type": "search",
                        "query": "q1",
                        "refuting_result": "r1",
                        "outcome": "passed",
                    },
                    {
                        "type": "quantitative",
                        "query": "q2",
                        "refuting_result": "r2",
                        "outcome": "passed",
                    },
                    {
                        "type": "boundary",
                        "query": "q3",
                        "refuting_result": "r3",
                        "outcome": "passed",
                    },
                ],
            }
        ]
    }
    assert audit_falsifiers(law_ok) == 0

    law_bad = {"laws": [{"name": "L2", "falsifiers": [{"type": "search", "outcome": "pending"}]}]}
    assert audit_falsifiers(law_bad) == 1

    cov = {
        "thresholds": {"k": 0.6, "p": 0.7},
        "rules": [
            {"name": "A", "coverage_k": 0.9, "confidence_p": 0.9},
            {"name": "B", "coverage_k": 0.2, "confidence_p": 0.95},
        ],
    }
    assert audit_coverage(cov) == 0
    print("ach_and_falsify: self-test OK")
    return 0


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    for name, help_text in (
        ("ach", "score an ACH matrix"),
        ("falsify", "audit the falsifiers of each law"),
        ("coverage", "test law coverage and confidence"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("path")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.cmd == "ach":
        code, _ = score_ach(load(args.path))
        return code
    if args.cmd == "falsify":
        return audit_falsifiers(load(args.path))
    if args.cmd == "coverage":
        return audit_coverage(load(args.path))
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))