"""Synthetic order and event catalog. Seed 59. Not customer commerce data."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

from connect_lab import SEED

N_ORDERS = 800
N_EVENTS = 1600
REGIONS = ("na", "eu", "apac")
STATUSES = ("paid", "refunded", "held")


@dataclass
class Catalog:
    seed: int
    orders: list[dict]
    events: list[dict]
    checksum: str


def build_catalog(seed: int = SEED) -> Catalog:
    orders = []
    for idx in range(1, N_ORDERS + 1):
        region = REGIONS[(idx - 1) % len(REGIONS)]
        status = STATUSES[(idx - 1) % len(STATUSES)]
        amount = 1000 + (idx * 17) % 90000
        orders.append(
            {
                "order_id": f"ORD-{idx:05d}",
                "region": region,
                "status": status,
                "amount_cents": amount,
                "event_date": f"2026-0{(idx % 9) + 1:d}-{(idx % 27) + 1:02d}",
            }
        )
    events = []
    for idx in range(1, N_EVENTS + 1):
        order = orders[(idx - 1) % N_ORDERS]
        events.append(
            {
                "event_id": f"EVT-{idx:05d}",
                "order_id": order["order_id"],
                "kind": "refund_signal" if order["status"] == "refunded" else "checkout",
                "weight": 1 + (idx % 5),
            }
        )
    # Inject a few dirty bronze rows for quality gates.
    orders.append(
        {
            "order_id": "ORD-BAD-0001",
            "region": "",
            "status": "paid",
            "amount_cents": -1,
            "event_date": "not-a-date",
        }
    )
    body = {"seed": seed, "orders": N_ORDERS + 1, "events": N_EVENTS}
    checksum = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    return Catalog(seed=seed, orders=orders, events=events, checksum=checksum)
