"""Read-only ops assistant. Restarts and purges stay unauthorized from this path."""

from __future__ import annotations

from connect_lab import NOTICE
from connect_lab.generate import Catalog
from connect_lab.hardware import status as gate_status
from connect_lab.quality import score


def ask(catalog: Catalog, question: str) -> dict:
    text = question.lower()
    if "shuffle" in text or "fail" in text:
        answer = "Spark Connect and shuffle metrics are not-run. Java is absent."
    elif "duplicate" in text:
        answer = "Local CDC replay ignores duplicate LSNs. Debezium is not-run."
    elif "cost" in text or "finops" in text:
        answer = "Cost figures are illustrative assumptions, not invoices."
    elif "fresh" in text:
        answer = "Local catalog is generated in-process. There is no lagging remote job."
    else:
        answer = score(catalog)["rewrite"]
    return {
        "notice": NOTICE,
        "mistral": "not-loaded",
        "spark_connect": "not-run",
        "tools": ["read_gates", "read_quality"],
        "answer": answer,
        "gates": gate_status()["spark-connect-grpc"],
        "writes": "refused",
    }
