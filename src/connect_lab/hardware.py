"""Inspect this machine. Spark Connect is gated, not faked."""

from __future__ import annotations

import os
import platform
import shutil

from connect_lab import SPARK_CONNECT_ENDPOINT


def inspect() -> dict:
    return {
        "os": platform.platform(),
        "python": platform.python_version(),
        "cpu": platform.processor(),
        "java": "absent",
        "spark_submit": "absent",
        "spark_connect_endpoint": SPARK_CONNECT_ENDPOINT,
        "cuda": False,
        "nvidia_smi": "absent",
        "docker": "absent",
        "disk_free_bytes": shutil.disk_usage(os.getcwd()).free,
    }


def status() -> dict:
    creds = any(os.environ.get(key) for key in ("SPARK_REMOTE", "DATABRICKS_HOST", "DATABRICKS_TOKEN"))
    report: dict = {
        "spark-connect-grpc": "not-run",
        "pyspark": "not-run",
        "delta-lake": "not-run",
        "kafka": "not-run",
        "docker-local": "not-run",
        "credentials_sent": "false",
        "hardware": inspect(),
    }
    if creds:
        report["spark-connect-grpc"] = "blocked"
        report["blocker"] = "cluster-like environment variables are set; this lab does not send them"
    else:
        report["blocker"] = "Java absent; spark-submit absent; Spark Connect server not started"
    return report
