"""Spark Connect gRPC adapter. Never silently substitutes a SparkSession."""

from connect_lab import NOTICE, SPARK_CONNECT_ENDPOINT


def connect_remote(url: str = SPARK_CONNECT_ENDPOINT) -> dict:
    return {
        "notice": NOTICE,
        "status": "not-run",
        "reason": "Java and a Spark Connect server are absent. No mock SparkSession is returned.",
        "endpoint": url,
        "transport": "grpc_not_opened",
    }
