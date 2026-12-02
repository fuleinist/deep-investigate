#!/usr/bin/env python3
"""Bi-temporal evidence ledger with supersede and PROV-O export.

Standard library only (SQLite). The ledger keeps retracted claims. It never
deletes a row.

Commands:
    python bitemporal_graph.py add --db graph.db --subj A --pred funds --obj B \
        --t-valid 2024-01-01 --admiralty B2 --pramana sabda --receipt <hmac>
    python bitemporal_graph.py list --db graph.db
    python bitemporal_graph.py active --db graph.db
    python bitemporal_graph.py export --db graph.db --out lineage.jsonld
    python bitemporal_graph.py --self-test

Times are ISO-8601 strings. `t_ingested` defaults to the current UTC time.
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from typing import List

SCHEMA = """
CREATE TABLE IF NOT EXISTS edges (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    subj          TEXT NOT NULL,
    pred          TEXT NOT NULL,
    obj           TEXT NOT NULL,
    t_valid       TEXT NOT NULL,
    t_invalid     TEXT,
    t_ingested    TEXT NOT NULL,
    admiralty     TEXT,
    pramana       TEXT,
    receipt_hmac  TEXT,
    superseded_by TEXT
);
CREATE INDEX IF NOT EXISTS edges_spo ON edges (subj, pred, obj);
"""

PRAMANA_TAGS = {"pratyaksa", "sabda", "anumana", "abhava"}


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def add_edge(
    conn: sqlite3.Connection,
    subj: str,
    pred: str,
    obj: str,
    t_valid: str,
    admiralty: str | None = None,
    pramana: str | None = None,
    receipt_hmac: str | None = None,
) -> int:
    """Insert an edge. Supersede a conflicting active edge. Never delete a row."""
    if pramana and pramana not in PRAMANA_TAGS:
        raise ValueError(f"unknown pramana tag: {pramana}")
    if admiralty and (len(admiralty) != 2 or admiralty[0] not in "ABCDEF"
                      or admiralty[1] not in "123456"):
        raise ValueError(f"bad admiralty grade: {admiralty}")
    stamped = now_utc()
    superseded: List[sqlite3.Row] = conn.execute(
        "SELECT id, obj FROM edges WHERE subj=? AND pred=? AND t_invalid IS NULL",
        (subj, pred),
    ).fetchall()
    for row in superseded:
        if row["obj"] == obj:
            continue
        conn.execute(
            "UPDATE edges SET t_invalid=?, superseded_by=? WHERE id=?",
            (t_valid, receipt_hmac or stamped, row["id"]),
        )
    cur = conn.execute(
        "INSERT INTO edges (subj, pred, obj, t_valid, t_ingested, admiralty,"
        " pramana, receipt_hmac) VALUES (?,?,?,?,?,?,?,?)",
        (subj, pred, obj, t_valid, stamped, admiralty, pramana, receipt_hmac),
    )
    conn.commit()
    return int(cur.lastrowid)


def rows(conn: sqlite3.Connection, only_active: bool = False) -> List[sqlite3.Row]:
    sql = "SELECT * FROM edges"
    if only_active:
        sql += " WHERE t_invalid IS NULL"
    sql += " ORDER BY subj, pred, t_valid"
    return conn.execute(sql).fetchall()


def print_rows(conn: sqlite3.Connection, only_active: bool = False) -> None:
    data = rows(conn, only_active)
    if not data:
        print("(no edges)")
        return
    head = f"{'id':>4}  {'subject':<16} {'predicate':<14} {'object':<18} {'valid':<12} {'invalid':<12} grade pramana"
    print(head)
    for r in data:
        print(
            f"{r['id']:>4}  {r['subj']:<16} {r['pred']:<14} {r['obj']:<18} "
            f"{r['t_valid']:<12} {str(r['t_invalid'] or '-'):<12} "
            f"{str(r['admiralty'] or '-'):<5} {str(r['pramana'] or '-')}"
        )


def export_prov(conn: sqlite3.Connection) -> dict:
    """Export a PROV-O JSON-LD lineage graph."""
    graph = []
    graph.append(
        {
            "@id": "urn:investigation",
            "@type": ["prov:Activity"],
            "prov:startedAtTime": min(
                (r["t_ingested"] for r in rows(conn)), default=now_utc()
            ),
        }
    )
    entities = set()
    for r in rows(conn):
        statement = f"urn:claim:{r['id']}"
        graph.append(
            {
                "@id": statement,
                "@type": ["prov:Entity", "di:Claim"],
                "di:subject": r["subj"],
                "di:predicate": r["pred"],
                "di:object": r["obj"],
                "prov:generatedAtTime": r["t_valid"],
                "di:admiraltyGrade": r["admiralty"],
                "di:pramanaTag": r["pramana"],
                "di:receipt": r["receipt_hmac"],
                "prov:wasGeneratedBy": {"@id": "urn:investigation"},
            }
        )
        if r["t_invalid"]:
            graph.append(
                {
                    "@id": statement,
                    "prov:invalidatedAtTime": r["t_invalid"],
                    "di:supersededBy": r["superseded_by"],
                }
            )
        entities.add(statement)
    return {
        "@context": {
            "prov": "http://www.w3.org/ns/prov#",
            "di": "https://example.org/deep-investigate#",
            "xsd": "http://www.w3.org/2001/XMLSchema#",
        },
        "@graph": graph,
    }


def self_test() -> int:
    tmp = tempfile.mkdtemp(prefix="bitemporal-")
    path = os.path.join(tmp, "graph.db")
    conn = connect(path)

    e1 = add_edge(conn, "A", "funds", "B", "2024-01-01", "B2", "sabda", "hmac-1")
    e2 = add_edge(conn, "A", "funds", "C", "2024-03-01", "D4", "sabda", "hmac-2")
    assert e1 != e2
    all_rows = rows(conn)
    assert len(all_rows) == 2, len(all_rows)
    old = [r for r in all_rows if r["id"] == e1][0]
    assert old["t_invalid"] == "2024-03-01", dict(old)
    assert old["superseded_by"] == "hmac-2", dict(old)
    assert len(rows(conn, only_active=True)) == 1

    # A repeated claim with the same object must not supersede itself.
    add_edge(conn, "A", "funds", "C", "2024-04-01", "D4", "sabda", "hmac-3")
    assert len(rows(conn, only_active=True)) == 2

    doc = export_prov(conn)
    assert doc["@graph"][0]["@type"] == ["prov:Activity"]
    claims = [n for n in doc["@graph"] if "di:subject" in n]
    assert len(claims) == 3, len(claims)

    try:
        add_edge(conn, "A", "funds", "D", "2024-05-01", "Z9", "sabda", "h")
    except ValueError:
        pass
    else:
        raise AssertionError("bad admiralty grade must be rejected")

    conn.close()
    print("bitemporal_graph: self-test OK")
    return 0


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")

    p_add = sub.add_parser("add", help="insert one edge")
    p_add.add_argument("--db", required=True)
    p_add.add_argument("--subj", required=True)
    p_add.add_argument("--pred", required=True)
    p_add.add_argument("--obj", required=True)
    p_add.add_argument("--t-valid", dest="t_valid", required=True)
    p_add.add_argument("--admiralty")
    p_add.add_argument("--pramana")
    p_add.add_argument("--receipt")

    for name in ("list", "active"):
        p = sub.add_parser(name)
        p.add_argument("--db", required=True)

    p_exp = sub.add_parser("export")
    p_exp.add_argument("--db", required=True)
    p_exp.add_argument("--out", required=True)

    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.cmd == "add":
        conn = connect(args.db)
        edge_id = add_edge(
            conn,
            args.subj,
            args.pred,
            args.obj,
            args.t_valid,
            args.admiralty,
            args.pramana,
            args.receipt,
        )
        print(f"inserted edge {edge_id}")
        return 0
    if args.cmd in ("list", "active"):
        conn = connect(args.db)
        print_rows(conn, only_active=args.cmd == "active")
        return 0
    if args.cmd == "export":
        conn = connect(args.db)
        doc = export_prov(conn)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2)
        print(f"wrote {args.out} ({len(doc['@graph'])} nodes)")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))