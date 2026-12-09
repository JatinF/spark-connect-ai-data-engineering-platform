# Architecture

Spark Connect's differentiator is a thin client that sends unresolved logical plans over gRPC to a Spark server. This lab implements that split in JSON in-process and **does not** open `sc://`. Java is absent, so the JVM Spark Connect server is not-run.

![Replication engine: analyst and approver, the Python API and Go control plane, the locally measured thin client, CDC and lakehouse path, Spark Connect run on GitHub Actions, and the external systems it would connect to.](diagrams/sketch-architecture.svg)

Pinned docs pair: Spark 4.0.x and Delta Lake 4.0.x. Those packages are not installed here.
