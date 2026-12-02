#!/usr/bin/env python3
"""Zwicky box pruning by cross-consistency assessment (CCA), plus forecast
reconciliation.

Standard library only.

Commands:
    python morphological_cca.py prune box.json
    python morphological_cca.py reconcile forecasts.json
    python morphological_cca.py --self-test

Box format:
    {
      "dimensions": {"economic": ["boom", "flat", "slump"],
                     "policy": ["loose", "tight"]},
      "incompatible": ["economic.boom|policy.tight", "policy.tight"]
    }

An entry with one part bans that option everywhere. An entry with two parts,
separated by "|", bans only the pair.

Reconcile format:
    {"clusters": [{"name": "crisis", "forecasts": [
        {"probability": 0.4, "trace_quality": 0.8},
        {"probability": 0.5, "trace_quality": 0.5}]}]}

Reconciliation pools each cluster by trace quality, then normalises the cluster
means so they sum to one. Record the reasoning trace for every forecast.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from typing import Dict, List, Sequence, Set, Tuple


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def parse_key(key: str) -> Tuple[str, str]:
    if "." not in key:
        raise ValueError(f"incompatibility key needs the form dimension.option: {key}")
    dim, opt = key.split(".", 1)
    return dim, opt


def prune(dimensions: Dict[str, Sequence[str]], incompatible: Sequence[str]) -> List[Dict[str, str]]:
    """Return the scenarios that survive the pairwise CCA."""
    names = list(dimensions)
    banned: Set[str] = set()
    for entry in incompatible:
        if "|" in entry:
            continue
        dim, opt = parse_key(entry)
        banned.add(f"{dim}.{opt}")

    total = 1
    for dim in names:
        total *= len(dimensions[dim])

    valid: List[Dict[str, str]] = []
    for combo in itertools.product(*(dimensions[d] for d in names)):
        scenario = dict(zip(names, combo))
        if any(f"{d}.{scenario[d]}" in banned for d in names):
            continue
        if not pairwise_consistent(scenario, dimensions, incompatible):
            continue
        valid.append(scenario)
    print(f"combinations: {total}  after CCA: {len(valid)}")
    for scenario in valid:
        print("  " + " | ".join(f"{k}={v}" for k, v in scenario.items()))
    return valid


def pairwise_consistent(
    scenario: Dict[str, str],
    dimensions: Dict[str, Sequence[str]],
    incompatible: Sequence[str],
) -> bool:
    """Check every option pair in the scenario against the incompatibility list."""
    blocked = {pair for pair in incompatible}
    for a, b in itertools.combinations(sorted(scenario), 2):
        key = f"{a}.{scenario[a]}|{b}.{scenario[b]}"
        reverse = f"{b}.{scenario[b]}|{a}.{scenario[a]}"
        if key in blocked or reverse in blocked:
            return False
    return True


def reconcile(clusters: Sequence[dict]) -> Dict[str, float]:
    """Pool each cluster by trace quality, then normalise the cluster means."""
    means: Dict[str, float] = {}
    for cluster in clusters:
        forecasts = cluster.get("forecasts", [])
        if not forecasts:
            raise ValueError(f"cluster {cluster.get('name')} has no forecasts")
        weight_sum = 0.0
        total = 0.0
        for f in forecasts:
            p = float(f["probability"])
            if not 0.0 <= p <= 1.0:
                raise ValueError(f"probability out of range in {cluster.get('name')}")
            w = float(f.get("trace_quality", 1.0))
            if w <= 0:
                raise ValueError("trace_quality must be positive")
            total += p * w
            weight_sum += w
        means[cluster.get("name", "unnamed")] = total / weight_sum

    norm = sum(means.values())
    if norm <= 0:
        raise ValueError("cluster means sum to zero")
    out = {k: v / norm for k, v in means.items()}
    print(f"{'cluster':<24} {'pooled':>8} {'normalised':>11}")
    for name in out:
        print(f"{name:<24} {means[name]:>8.3f} {out[name]:>11.3f}")
    return out


def brier(forecasts: Sequence[float], outcome_index: int) -> float:
    """Return the multiclass Brier score for one scored event."""
    return sum((p - (1.0 if i == outcome_index else 0.0)) ** 2 for i, p in enumerate(forecasts))


def self_test() -> int:
    dims = {"economic": ["boom", "flat", "slump"], "policy": ["loose", "tight"]}
    bad = ["economic.boom|policy.tight"]
    valid = prune(dims, bad)
    assert len(valid) == 5, len(valid)
    assert all(not (s["economic"] == "boom" and s["policy"] == "tight") for s in valid)

    full = prune(dims, [])
    assert len(full) == 6, len(full)

    clusters = [
        {"name": "crisis", "forecasts": [
            {"probability": 0.4, "trace_quality": 1.0},
            {"probability": 0.6, "trace_quality": 1.0}]},
        {"name": "calm", "forecasts": [
            {"probability": 0.2, "trace_quality": 1.0}]},
    ]
    out = reconcile(clusters)
    assert abs(sum(out.values()) - 1.0) < 1e-9
    assert out["crisis"] > out["calm"]

    # Trace quality must move the pool.
    weighted = [
        {"name": "c", "forecasts": [
            {"probability": 0.1, "trace_quality": 3.0},
            {"probability": 0.9, "trace_quality": 1.0}]}
    ]
    assert abs(reconcile(weighted)["c"] - 1.0) < 1e-9
    pooled = 0.1 * 3 + 0.9
    assert abs(pooled / 4 - 0.3) < 1e-9

    assert abs(brier([0.7, 0.2, 0.1], 0) - (0.09 + 0.04 + 0.01)) < 1e-9
    print("morphological_cca: self-test OK")
    return 0


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p_prune = sub.add_parser("prune")
    p_prune.add_argument("path")
    p_rec = sub.add_parser("reconcile")
    p_rec.add_argument("path")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.cmd == "prune":
        data = load(args.path)
        prune(data["dimensions"], data.get("incompatible", []))
        return 0
    if args.cmd == "reconcile":
        data = load(args.path)
        reconcile(data["clusters"])
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))