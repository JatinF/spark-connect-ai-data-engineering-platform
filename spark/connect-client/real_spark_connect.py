"""Genuine Spark Connect client. Requires SPARK_CONNECT_URL=sc://... Never uses local[*] or pandas."""

from __future__ import annotations

import contextlib
import io
import json
import os
import platform
import time
from datetime import UTC, datetime
from pathlib import Path

NOTICE = "SYNTHETIC_CONNECT_NOT_A_SPARK_CLUSTER"


def require_endpoint() -> str:
    url = os.environ.get("SPARK_CONNECT_URL", "")
    if not url.startswith("sc://"):
        raise SystemExit("SPARK_CONNECT_URL must start with sc://. This script does not start local[*] or pandas.")
    return url


def session_module(spark) -> str:
    return type(spark).__module__


def run() -> dict:
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F

    url = require_endpoint()
    rows = int(os.environ.get("SPARK_CONNECT_ROWS", "1000000"))
    partitions = int(os.environ.get("SPARK_CONNECT_PARTITIONS", "8"))
    started = time.perf_counter()
    spark = SparkSession.builder.remote(url).appName("replication-connect-bench").getOrCreate()
    module = session_module(spark)
    if not module.startswith("pyspark.sql.connect"):
        spark.stop()
        raise SystemExit(f"session module {module} is not Spark Connect")

    df = (
        spark.range(0, rows, 1, partitions)
        .withColumn("region", F.col("id") % 10)
        .withColumn("amount", F.col("id") * 2)
    )
    agg = df.groupBy("region").agg(F.count("*").alias("n"), F.sum("amount").alias("total"))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        agg.explain(extended=True)
    plan_text = buf.getvalue()
    collected = [{k: int(r[k]) for k in r.asDict()} for r in agg.orderBy("region").collect()]
    n_regions = len(collected)
    count_total = sum(item["n"] for item in collected)
    sql_count = spark.sql(f"SELECT COUNT(*) AS c FROM RANGE({rows})").collect()[0]["c"]
    dim = spark.range(0, 10).toDF("region")
    joined = df.join(dim, "region").count()
    expected_sum_id = rows * (rows - 1) // 2
    sum_id = df.agg(F.sum("id")).collect()[0][0]
    elapsed_ms = (time.perf_counter() - started) * 1000
    spark.stop()
    report = {
        "notice": NOTICE,
        "status": "ran",
        "protocol": "spark_connect_grpc",
        "endpoint": url,
        "session_module": module,
        "local_star_fallback": False,
        "pandas_fallback": False,
        "rows": rows,
        "partitions": partitions,
        "region_groups": n_regions,
        "count_total": int(count_total),
        "sql_count": int(sql_count),
        "join_count": int(joined),
        "sum_id": int(sum_id),
        "expected_sum_id": expected_sum_id,
        "correct": count_total == rows and sql_count == rows and int(sum_id) == expected_sum_id and n_regions == 10,
        "duration_ms": round(elapsed_ms, 4),
        "spark_version_pin": "4.0.0",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "captured_at": datetime.now(UTC).isoformat(),
        "query_plan_preview": plan_text[:4000] if plan_text else "",
    }
    return report


def write_reports(report: dict, plan_text: str, env: dict) -> None:
    root = Path(__file__).resolve().parents[2]
    out = root / "reports"
    out.mkdir(parents=True, exist_ok=True)
    (out / "real_spark_connect.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (out / "query_plan.txt").write_text(plan_text or report.get("query_plan_preview") or "", encoding="utf-8")
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n", encoding="utf-8")
    md = "\n".join(
        [
            "# Spark Connect benchmark",
            "",
            f"Status: `{report['status']}`",
            f"Session module: `{report['session_module']}`",
            f"Rows: {report['rows']}",
            f"Correct: {report['correct']}",
            f"Duration_ms: {report['duration_ms']}",
            f"Endpoint: `{report['endpoint']}`",
            "",
            "This run used Spark Connect gRPC. It did not use pandas or local[*] on the client.",
            "",
        ]
    )
    (out / "benchmark_report.md").write_text(md, encoding="utf-8")


def env_block() -> dict:
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "java_home": os.environ.get("JAVA_HOME"),
        "spark_home": os.environ.get("SPARK_HOME"),
        "spark_connect_url": os.environ.get("SPARK_CONNECT_URL"),
        "notice": NOTICE,
    }


def main() -> int:
    report = run()
    write_reports(report, report.get("query_plan_preview") or "", env_block())
    print(json.dumps({k: report[k] for k in ("status", "session_module", "rows", "correct", "duration_ms")}, indent=2))
    return 0 if report["correct"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
