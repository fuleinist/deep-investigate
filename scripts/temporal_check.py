#!/usr/bin/env python3
"""Allen interval algebra solver and FRACTAL concern accumulator.

Deterministic. Standard library only.

Usage:
    python temporal_check.py check timeline.json
    python temporal_check.py --concern 0.10 0.65 0.95 --lambda 0.35
    python temporal_check.py --self-test

Timeline input format:
    {
      "events": {"e1": {"start": 1, "end": 3}, "e2": {"start": 5, "end": 9}},
      "constraints": [["e1", "before", "e2"], ["e2", "overlaps", "e3"]]
    }

"events" is optional. Give integer or ISO-8601 timestamps. A stated constraint
is intersected with the relation derived from the timestamps. An empty relation
set proves that the timeline is impossible.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from typing import Dict, Iterable, List, Sequence, Set, Tuple

# The thirteen basic relations of Allen's interval algebra.
BASIC: Tuple[str, ...] = (
    "before",
    "meets",
    "overlaps",
    "starts",
    "during",
    "finishes",
    "equals",
    "after",
    "met_by",
    "overlapped_by",
    "started_by",
    "contains",
    "finished_by",
)

ALL: frozenset = frozenset(BASIC)

INVERSE: Dict[str, str] = {
    "before": "after",
    "after": "before",
    "meets": "met_by",
    "met_by": "meets",
    "overlaps": "overlapped_by",
    "overlapped_by": "overlaps",
    "starts": "started_by",
    "started_by": "starts",
    "during": "contains",
    "contains": "during",
    "finishes": "finished_by",
    "finished_by": "finishes",
    "equals": "equals",
}


def relation(a: Tuple[int, int], b: Tuple[int, int]) -> str:
    """Return the exact Allen relation between two intervals."""
    a1, a2 = a
    b1, b2 = b
    # Disjoint, in both directions.
    if a2 < b1:
        return "before"
    if a2 == b1:
        return "meets"
    if a1 > b2:
        return "after"
    if a1 == b2:
        return "met_by"
    # Identical start point.
    if a1 == b1:
        if a2 == b2:
            return "equals"
        return "starts" if a2 < b2 else "started_by"
    # Identical end point.
    if a2 == b2:
        return "finishes" if a1 > b1 else "finished_by"
    # Nested.
    if a1 < b1 and a2 > b2:
        return "contains"
    if a1 > b1 and a2 < b2:
        return "during"
    # Staggered.
    if a1 < b1 < a2 < b2:
        return "overlaps"
    if b1 < a1 < b2 < a2:
        return "overlapped_by"
    raise ValueError(f"unclassified pair {a} {b}")


def _intervals(lo: int = 0, hi: int = 8) -> Iterable[Tuple[int, int]]:
    for s in range(lo, hi):
        for e in range(s + 1, hi + 1):
            yield (s, e)


def build_composition(hi: int = 8) -> Dict[Tuple[str, str], frozenset]:
    """Build the composition table by enumeration.

    Every configuration of three intervals reduces to an ordering of six
    endpoints, with ties. Eight distinct points realise every ordering, so the
    enumeration yields the exact Allen composition table.
    """
    ivs = list(_intervals(0, hi))
    table: Dict[Tuple[str, str], Set[str]] = {}
    for a, b, c in itertools.product(ivs, repeat=3):
        r1 = relation(a, b)
        r2 = relation(b, c)
        table.setdefault((r1, r2), set()).add(relation(a, c))
    return {k: frozenset(v) for k, v in table.items()}


COMPOSE: Dict[Tuple[str, str], frozenset] = build_composition()


def compose(left: Set[str], right: Set[str]) -> Set[str]:
    """Compose two relation sets."""
    out: Set[str] = set()
    for r1 in left:
        for r2 in right:
            out |= COMPOSE[(r1, r2)]
    return out


def inverse_set(relations: Set[str]) -> Set[str]:
    return {INVERSE[r] for r in relations}


def constraint_network(
    events: Dict[str, Tuple[int, int]] | None,
    constraints: Sequence[Sequence[str]],
) -> Tuple[Dict[Tuple[str, str], Set[str]], List[str]]:
    """Initialise the relation network from timestamps and stated constraints."""
    nodes: List[str] = sorted({e for c in constraints for e in (c[0], c[2])})
    if events:
        nodes = sorted(set(nodes) | set(events))
    rel: Dict[Tuple[str, str], Set[str]] = {
        (i, j): set(ALL) for i in nodes for j in nodes
    }
    for i in nodes:
        rel[(i, i)] = {"equals"}
    for i, j in itertools.permutations(nodes, 2):
        if events and i in events and j in events:
            rel[(i, j)] = {relation(events[i], events[j])}
    for subj, rel_name, obj in constraints:
        if rel_name not in ALL:
            raise ValueError(f"unknown relation: {rel_name}")
        rel[(subj, obj)] &= {rel_name}
        rel[(obj, subj)] &= {INVERSE[rel_name]}
    return rel, nodes


def propagate(
    rel: Dict[Tuple[str, str], Set[str]], nodes: Sequence[str]
) -> Tuple[Dict[Tuple[str, str], Set[str]], List[Tuple[str, str]]]:
    """Run path consistency until the network is stable or a pair is empty."""
    changed = True
    conflicts: List[Tuple[str, str]] = []

    def note_empty() -> None:
        for i, j in itertools.permutations(nodes, 2):
            if i < j and not rel[(i, j)] and (i, j) not in conflicts:
                conflicts.append((i, j))

    note_empty()
    while changed:
        changed = False
        for k in nodes:
            for i in nodes:
                if i == k:
                    continue
                rik = rel[(i, k)]
                for j in nodes:
                    if j == k or j == i:
                        continue
                    derived = compose(rik, rel[(k, j)])
                    new = rel[(i, j)] & derived
                    if new != rel[(i, j)]:
                        rel[(i, j)] = new
                        rel[(j, i)] = rel[(j, i)] & inverse_set(new)
                        changed = True
                    if not rel[(i, j)]:
                        pair = (i, j) if i < j else (j, i)
                        if pair not in conflicts:
                            conflicts.append(pair)
    note_empty()
    return rel, conflicts


def parse_timestamp(value) -> int:
    """Accept an integer, a float, or an ISO-8601 string."""
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value)
    digits = "".join(ch for ch in text if ch.isdigit())
    if not digits:
        raise ValueError(f"unparsable timestamp: {text}")
    return int(digits[:14])


def load_timeline(path: str) -> Tuple[Dict[str, Tuple[int, int]] | None, List[List[str]]]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    events = None
    if data.get("events"):
        events = {}
        for name, span in data["events"].items():
            start = parse_timestamp(span["start"])
            end = parse_timestamp(span["end"])
            if end <= start:
                raise ValueError(f"event {name} has end <= start")
            events[name] = (start, end)
    constraints = data.get("constraints", [])
    for c in constraints:
        if len(c) != 3:
            raise ValueError(f"bad constraint: {c}")
    return events, constraints


def check(events, constraints) -> int:
    rel, nodes = constraint_network(events, constraints)
    for i, j in itertools.permutations(nodes, 2):
        if not rel[(i, j)]:
            print(f"IMPOSSIBLE: no relation holds between {i} and {j}")
            return 1
    rel, conflicts = propagate(rel, nodes)
    if conflicts:
        print("INCONSISTENT timeline")
        for i, j in conflicts:
            print(f"  contradiction between {i} and {j}")
        return 1
    print("CONSISTENT timeline")
    for i, j in sorted(rel):
        if i < j:
            print(f"  {i} {sorted(rel[(i, j)])} {j}")
    return 0


def concern(values: Sequence[float], lam: float = 0.35, start: float = 0.12) -> int:
    """Print the FRACTAL concern trace for a sequence of evidence values."""
    if not 0 < lam <= 1:
        raise ValueError("lambda must be in (0, 1]")
    c = start
    print(f"step  e(t)   c(t)    state")
    print(f"   0    --  {c:0.3f}  {state_of(c)}")
    for step, e in enumerate(values, start=1):
        c = (1 - lam) * c + lam * e
        print(f"{step:4d}  {e:0.2f}  {c:0.3f}  {state_of(c)}")
        if c >= 0.75:
            print("BREACH: stop the run and report the broken assumption")
            return 1
    return 0


def state_of(score: float) -> str:
    if score >= 0.75:
        return "BREACH"
    if score >= 0.45:
        return "CONCERN"
    return "NOMINAL"


def self_test() -> int:
    # Known entries of Allen's composition table.
    assert COMPOSE[("before", "before")] == {"before"}, COMPOSE[("before", "before")]
    assert COMPOSE[("meets", "meets")] == {"before"}
    assert COMPOSE[("starts", "starts")] == {"starts"}
    assert COMPOSE[("during", "during")] == {"during"}
    assert COMPOSE[("equals", "during")] == {"during"}
    assert COMPOSE[("overlaps", "overlaps")] == {"before", "meets", "overlaps"}
    assert COMPOSE[("before", "after")] == set(ALL), "before o after must be universal"

    # A direct loop must fail.
    rel, nodes = constraint_network(
        None, [["a", "before", "b"], ["b", "before", "c"], ["c", "before", "a"]]
    )
    _, conflicts = propagate(rel, nodes)
    assert conflicts, "direct cycle must be rejected"

    # A subtle impossibility: a during b, b before c, c during a.
    rel, nodes = constraint_network(
        None, [["a", "during", "b"], ["b", "before", "c"], ["c", "during", "a"]]
    )
    _, conflicts = propagate(rel, nodes)
    assert conflicts, "subtle cycle must be rejected"

    # A consistent alibi must pass.
    rel, nodes = constraint_network(
        None,
        [
            ["suspect", "during", "city_visit"],
            ["city_visit", "before", "robbery"],
            ["suspect", "during", "alibi_window"],
            ["alibi_window", "before", "robbery"],
        ],
    )
    _, conflicts = propagate(rel, nodes)
    assert not conflicts, "valid alibi must pass"

    # Timestamps that contradict a stated constraint must fail.
    events = {"a": (1, 2), "b": (5, 6)}
    rel, nodes = constraint_network(events, [["b", "before", "a"]])
    _, conflicts = propagate(rel, nodes)
    assert conflicts, "timestamp contradiction must fail"

    # Concern accumulator: a refutation must reach BREACH.
    assert state_of(0.0) == "NOMINAL"
    assert state_of(0.5) == "CONCERN"
    assert state_of(0.8) == "BREACH"
    c = 0.12
    for _ in range(6):
        c = 0.65 * c + 0.35 * 0.95
    assert c >= 0.75, c
    print("temporal_check: self-test OK")
    return 0


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    chk = sub.add_parser("check", help="check a timeline JSON file")
    chk.add_argument("path")
    con = sub.add_parser("concern", help="print a concern trace")
    con.add_argument("values", nargs="+", type=float)
    con.add_argument("--lambda", dest="lam", type=float, default=0.35)
    ap.add_argument("--concern", dest="concern_flag", nargs="*", type=float)
    ap.add_argument("--lambda", dest="lam_flag", type=float, default=0.35)
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.concern_flag is not None:
        return concern(args.concern_flag, args.lam_flag)
    if args.cmd == "check":
        events, constraints = load_timeline(args.path)
        return check(events, constraints)
    if args.cmd == "concern":
        return concern(args.values, args.lam)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))