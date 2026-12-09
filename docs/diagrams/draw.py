"""Architecture diagram definitions.

Writes docs/diagrams/sketch-*.svg. Edit the specs here, never the SVGs.
Output is deterministic (seeded jitter).
"""

from pathlib import Path

from sketch import write_all

OUT = Path(__file__).resolve().parent

DIAGRAMS = {
    "sketch-architecture": {
        "title": "Replication engine: Spark Connect client, Go control plane, lakehouse",
        "subtitle": "SYNTHETIC_CONNECT_NOT_A_SPARK_CLUSTER. Records are fixtures. "
        "Dashed boxes need systems this host does not have.",
        "rows": [
            {
                "label": "People",
                "color": "gray",
                "boxes": [
                    ("an", "Analyst", "cannot lease or purge", "white"),
                    ("ap", "Human approver", "leases jobs · approves purge", "white"),
                ],
            },
            {
                "label": "Services",
                "color": "blue",
                "boxes": [
                    ("api", "Python FastAPI :8773", None, "blue"),
                    ("go", "Go control plane :8780", "job lease · purge gate", "blue"),
                ],
            },
            {
                "groups": [
                    {
                        "label": "Local path (measured on this host)",
                        "color": "green",
                        "frac": 2,
                        "cols": 2,
                        "boxes": [
                            ("thin", "Thin DataFrame client", "unresolved JSON plans", "green"),
                            ("eng", "Pandas plan engine", "executes the plans", "green"),
                            ("cdc", "Idempotent CDC replay", "10 duplicates ignored\n0 lost "
                             "changes", "green"),
                            ("lake", "Bronze → silver → gold", "800 silver orders\nna · eu · "
                             "apac", "green"),
                        ],
                    },
                    {
                        "label": "Spark Connect (GitHub Actions)",
                        "color": "blue",
                        "frac": 1,
                        "cols": 1,
                        "boxes": [
                            ("cl", "pyspark[connect] 4.0.0", "remote client\nno local[*] or "
                             "pandas", "blue"),
                            ("srv", "SparkConnectServer", "Spark 4.0.0 · :15002\n1M rows · "
                             "sum matched", "blue"),
                        ],
                    },
                ]
            },
            {
                "label": "Needs external systems",
                "color": "gray",
                "fill": "white",
                "dash": "6 5",
                "boxes": [
                    ("delta", "Delta Connect 4.0", None),
                    ("dbz", "Debezium + Kafka", None),
                    ("hana", "SAP HANA", None),
                    ("java", "Spring Boot API", "needs a JDK on this host"),
                ],
            },
        ],
        "edges": [
            ("an", "api", None),
            ("ap", "go", None),
            ("api", "thin", None),
            ("thin", "eng", None),
            ("cdc", "lake", None),
            ("cl", "srv", "gRPC"),
        ],
        "notes": [
            "Spark Connect run 48241125324: 1,000,000 rows in 6212.2 ms, integration test "
            "passed. Server master local[2], not a multi-node cluster.",
        ],
    },
}

if __name__ == "__main__":
    write_all(DIAGRAMS, OUT)
