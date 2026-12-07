"""Deterministic data-quality and rewrite hints. Not a hosted LLM."""

from __future__ import annotations

from connect_lab import NOTICE
from connect_lab.generate import Catalog


def score(catalog: Catalog) -> dict:
    dirty = [row for row in catalog.orders if row["amount_cents"] <= 0 or not row["region"]]
    refunded = [row for row in catalog.orders if row["status"] == "refunded"]
    return {
        "notice": NOTICE,
        "assistant": "heuristic_not_llm",
        "n_orders": len(catalog.orders),
        "dirty_rows": len(dirty),
        "refund_rate": round(len(refunded) / max(len(catalog.orders), 1), 4),
        "rewrite": "Filter amount_cents > 0 and non-empty region before gold aggregates.",
        "partition_hint": "event_date has low cardinality in this fixture; do not claim a pruning win.",
    }
