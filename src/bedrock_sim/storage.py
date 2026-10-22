"""SQLite persistence and view loader for Bedrock routing simulator."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from bedrock_sim.engine import RoutingReport


def persist_reports(
    db_path: Path,
    reports: list[RoutingReport],
    views_sql_path: Path | None = None,
) -> None:
    """Persist routing event traces and SLO findings into SQLite."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(
            """
            DROP TABLE IF EXISTS routing_events;
            DROP TABLE IF EXISTS routing_findings;
            CREATE TABLE routing_events (
                req_id TEXT NOT NULL,
                policy_name TEXT NOT NULL,
                served_by TEXT NOT NULL,
                status TEXT NOT NULL,
                attempts INTEGER NOT NULL,
                cost_usd REAL NOT NULL
            );
            CREATE TABLE routing_findings (
                code TEXT NOT NULL,
                policy_name TEXT NOT NULL,
                detail TEXT NOT NULL
            );
            """
        )
        for rep in reports:
            conn.executemany(
                "INSERT INTO routing_events VALUES (?, ?, ?, ?, ?, ?)",
                [
                    (t.req_id, t.policy_name, t.served_by, t.status, t.attempts, t.cost_usd)
                    for t in rep.traces
                ],
            )
            conn.executemany(
                "INSERT INTO routing_findings VALUES (?, ?, ?)",
                [(f.code, f.policy_name, f.detail) for f in rep.findings],
            )
        if views_sql_path and views_sql_path.exists():
            conn.executescript(views_sql_path.read_text(encoding="utf-8"))
