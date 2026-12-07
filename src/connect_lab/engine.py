"""Local plan executor. Not Apache Spark Connect. Not a JVM SparkSession."""

from __future__ import annotations

from collections import defaultdict

from connect_lab import LOCAL_ENGINE, NOTICE
from connect_lab.errors import LabError
from connect_lab.generate import Catalog
from connect_lab.plans import plan_fingerprint, validate


def execute(catalog: Catalog, plan: dict) -> dict:
    validate(plan)
    rows = _eval(catalog, plan)
    return {
        "notice": NOTICE,
        "engine": LOCAL_ENGINE,
        "spark_connect": "not-run",
        "plan_id": plan_fingerprint(plan),
        "n": len(rows),
        "rows": rows[:200],
    }


def medallion(catalog: Catalog) -> dict:
    bronze_orders = [row for row in catalog.orders]
    silver = [row for row in bronze_orders if row["amount_cents"] > 0 and row["region"] in {"na", "eu", "apac"}]
    gold_map: dict[str, int] = defaultdict(int)
    for row in silver:
        gold_map[str(row["region"])] += int(row["amount_cents"])
    gold = [{"region": key, "amount_cents": value} for key, value in sorted(gold_map.items())]
    return {
        "notice": NOTICE,
        "engine": LOCAL_ENGINE,
        "bronze_orders": len(bronze_orders),
        "silver_orders": len(silver),
        "gold_regions": gold,
        "dropped_dirty": len(bronze_orders) - len(silver),
    }


def _eval(catalog: Catalog, plan: dict) -> list[dict]:
    op = plan["op"]
    if op == "scan":
        table = plan["table"]
        if table == "bronze_orders":
            return list(catalog.orders)
        if table == "bronze_events":
            return list(catalog.events)
        if table == "silver_orders":
            return [row for row in catalog.orders if row["amount_cents"] > 0 and row["region"]]
        if table == "gold_region":
            return medallion(catalog)["gold_regions"]
        raise LabError("unknown_table", table)
    child_rows = _eval(catalog, plan["child"])
    if op == "filter":
        pred = plan["pred"]
        return [row for row in child_rows if int(row.get(pred["col"], 0)) > int(pred["value"])]
    if op == "project":
        cols = plan["columns"]
        return [{col: row.get(col) for col in cols} for row in child_rows]
    if op == "aggregate":
        metric = plan["metric"]
        keys = plan["keys"]
        buckets: dict[tuple, int] = defaultdict(int)
        counts: dict[tuple, int] = defaultdict(int)
        for row in child_rows:
            key = tuple(str(row.get(k, "")) for k in keys)
            buckets[key] += int(row.get(metric, 0) or 0)
            counts[key] += 1
        out = []
        for key, total in sorted(buckets.items()):
            item: dict = {keys[i]: key[i] for i in range(len(keys))}
            item[f"sum_{metric}"] = total
            item["n"] = counts[key]
            out.append(item)
        return out
    raise LabError("unknown_op", op)
