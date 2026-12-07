"""FinOps estimates. Prices are assumptions, not cloud quotes."""

from __future__ import annotations

from connect_lab import NOTICE


def estimate(
    data_gb: float = 1.0,
    compute_per_hour: float = 16.0,
    hours: float = 1.0,
    storage_per_gb_month: float = 0.023,
    egress_per_gb: float = 0.09,
    egress_fraction: float = 0.10,
) -> dict:
    compute = compute_per_hour * hours
    storage = storage_per_gb_month * data_gb
    egress = egress_per_gb * data_gb * egress_fraction
    combined = compute + storage + egress
    return {
        "notice": NOTICE,
        "kind": "illustrative_assumption_not_invoice",
        "data_gb": data_gb,
        "compute_usd": round(compute, 4),
        "storage_usd": round(storage, 4),
        "egress_usd": round(egress, 4),
        "combined_usd": round(combined, 4),
        "usd_per_gb": round(combined / max(data_gb, 1e-9), 4),
        "measured_duration_ms": None,
        "measured_bytes": None,
    }
