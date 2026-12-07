from __future__ import annotations

import json
import time
from pathlib import Path

from connect_lab import NOTICE, __version__
from connect_lab.cdc import apply_idempotent, snapshot_events
from connect_lab.client import LocalSession
from connect_lab.connectors import discover
from connect_lab.engine import medallion
from connect_lab.errors import LabError
from connect_lab.finops import estimate
from connect_lab.generate import build_catalog
from connect_lab.governance import Store, require_actor
from connect_lab.hardware import status as gate_status
from connect_lab.lifecycle import approve, propose
from connect_lab.quality import score
from connect_lab.spark_connect import connect_remote


def run_local(db_path: Path | None = None) -> dict:
    started = time.perf_counter()
    catalog = build_catalog()
    session = LocalSession(catalog)
    collected = session.table("bronze_orders").filter_amount_gt(0).group_sum("region").collect()
    layers = medallion(catalog)
    quality = score(catalog)
    store = Store(db_path or Path("var/exp.db"))
    analyst = require_actor("lab-analyst")
    approver = require_actor("lab-approver")
    try:
        job = store.draft(analyst, collected["plan_id"])
        blocked = False
        try:
            store.approve_run(analyst, job["id"])
        except LabError:
            blocked = True
        opened = store.approve_run(approver, job["id"])
        purge_blocked = False
        proposal = propose(analyst, "bronze_orders")
        try:
            approve(analyst, proposal)
        except LabError:
            purge_blocked = True
        purge_ok = approve(approver, proposal)
    finally:
        store.close()
    cdc = apply_idempotent(snapshot_events(catalog))
    elapsed = (time.perf_counter() - started) * 1000
    return {
        "notice": NOTICE,
        "version": __version__,
        "checksum": catalog.checksum,
        "duration_ms": round(elapsed, 4),
        "query_n": collected["n"],
        "query_engine": collected["engine"],
        "gold_regions": layers["gold_regions"],
        "silver_orders": layers["silver_orders"],
        "dropped_dirty": layers["dropped_dirty"],
        "quality": quality,
        "spark_connect": connect_remote(),
        "connectors": discover(catalog),
        "cdc": cdc,
        "finops": estimate(data_gb=1.0, hours=1.0),
        "analyst_cannot_run": blocked,
        "approver_ran": opened["status"],
        "unapproved_purge_blocked": purge_blocked,
        "approved_purge": purge_ok["status"],
        "gates": gate_status(),
        "dataset_profile": "small",
        "planned_records": 9660000,
        "generated_records": len(catalog.orders) + len(catalog.events),
        "price": None,
        "tokens": 0,
        "release": "NO-GO",
    }


def main() -> int:
    report = run_local()
    path = Path("benchmarks/latest.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"silver_orders": report["silver_orders"], "release": report["release"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
