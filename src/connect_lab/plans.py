"""Unresolved logical plans. This is a Connect-shaped protocol, not protobuf gRPC."""

from __future__ import annotations

from connect_lab.errors import LabError


def scan(table: str) -> dict:
    if table not in {"bronze_orders", "bronze_events", "silver_orders", "gold_region"}:
        raise LabError("unknown_table", f"table {table} is not in the synthetic catalog")
    return {"op": "scan", "table": table}


def filter_gt(child: dict, column: str, value: int) -> dict:
    return {"op": "filter", "child": child, "pred": {"col": column, "cmp": "gt", "value": value}}


def project(child: dict, columns: list[str]) -> dict:
    return {"op": "project", "child": child, "columns": columns}


def aggregate(child: dict, keys: list[str], metric: str) -> dict:
    return {"op": "aggregate", "child": child, "keys": keys, "metric": metric}


def plan_fingerprint(plan: dict) -> str:
    import hashlib
    import json

    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()[:16]


def validate(plan: dict) -> None:
    if not isinstance(plan, dict) or "op" not in plan:
        raise LabError("invalid_plan", "plan must be an object with op")
    op = plan["op"]
    if op == "scan":
        return
    child = plan.get("child")
    if not isinstance(child, dict):
        raise LabError("invalid_plan", "non-scan ops need a child")
    validate(child)
