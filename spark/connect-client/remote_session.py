"""Spark Connect client. Never falls back to local[*]."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from connect_lab import NOTICE, SPARK_CONNECT_ENDPOINT


def main() -> int:
    url = os.environ.get("SPARK_CONNECT_URL", "")
    report = {
        "notice": NOTICE,
        "experiment": "spark_connect_remote",
        "endpoint": url or SPARK_CONNECT_ENDPOINT,
        "local_star_fallback": False,
        "spark_version_pin": "4.0.x documented, not installed",
        "delta_version_pin": "4.0.x documented, not installed",
    }
    if not url:
        report["status"] = "not-run"
        report["reason"] = "SPARK_CONNECT_URL is unset. This client does not start SparkSession.builder.master('local[*]')."
        Path("benchmarks").mkdir(exist_ok=True)
        Path("benchmarks/spark_connect.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 2
    # A real remote session would call SparkSession.builder.remote(url) here.
    report["status"] = "blocked"
    report["reason"] = "A URL is set; this lab does not open gRPC from the build host."
    print(json.dumps(report, indent=2))
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
