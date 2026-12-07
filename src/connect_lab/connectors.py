"""Common connector interface. SAP HANA and S/4 are synthetic fixtures."""

from __future__ import annotations

from connect_lab import NOTICE
from connect_lab.generate import Catalog


def discover(catalog: Catalog) -> list[dict]:
    return [
        {"id": "pg-synth", "kind": "postgres_fixture", "status": "local_rows", "n": len(catalog.orders)},
        {"id": "files-synth", "kind": "csv_json_parquet", "status": "in_memory", "n": len(catalog.events)},
        {"id": "rest-synth", "kind": "local_rest", "status": "fastapi", "n": 1},
        {"id": "sap-hana-synth", "kind": "simulated_not_hana", "status": "fixture", "n": 20},
        {"id": "sap-s4-synth", "kind": "simulated_erp_extract", "status": "fixture", "n": 20},
        {"id": "salesforce-synth", "kind": "synthetic_rest", "status": "fixture", "n": 20},
        {"id": "kafka-synth", "kind": "kafka", "status": "not-run", "n": 0},
        {"id": "debezium-synth", "kind": "debezium", "status": "not-run", "n": 0},
    ]


def sap_hana_rows() -> list[dict]:
    return [{"notice": NOTICE, "material": f"MAT-{i:04d}", "plant": "SYN-1000", "qty": i} for i in range(1, 21)]
