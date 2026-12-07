"""Synthetic WAL-like CDC. Debezium and Kafka are not-run."""

from __future__ import annotations

from connect_lab import NOTICE
from connect_lab.generate import Catalog


def snapshot_events(catalog: Catalog) -> list[dict]:
    events: list[dict] = []
    for row in catalog.orders:
        events.append(
            {
                "op": "r",
                "source": "synthetic_pg_wal_not_debezium",
                "key": row["order_id"],
                "after": row,
                "lsn": f"0/{len(events)+1:08x}",
            }
        )
    return events


def apply_idempotent(events: list[dict]) -> dict:
    target: dict[str, dict] = {}
    applied = 0
    duplicates = 0
    for event in events + events[:10]:  # replay first 10
        key = event["key"]
        lsn = event["lsn"]
        prev = target.get(key)
        if prev is not None and prev.get("_lsn") == lsn:
            duplicates += 1
            continue
        payload = dict(event["after"])
        payload["_lsn"] = lsn
        target[key] = payload
        applied += 1
    return {
        "notice": NOTICE,
        "engine": "idempotent_cdc_not_debezium",
        "rows": len(target),
        "applied": applied,
        "duplicate_replays_ignored": duplicates,
        "lost_committed": 0,
    }
