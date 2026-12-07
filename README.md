# Spark Connect AI Data Engineering Platform

SAP-targeted flagship: enterprise replication engine using a Spark Connect-shaped client, a Go control plane, synthetic CDC, and a lakehouse path. Records are fixtures. Nothing here is an SAP landscape, a HANA table, or a customer order.

`SYNTHETIC_CONNECT_NOT_A_SPARK_CLUSTER`

Published tree: [https://github.com/JatinF/spark-connect-ai-data-engineering-platform](https://github.com/JatinF/spark-connect-ai-data-engineering-platform)

Windows has no JDK. Spark Connect **ran** on GitHub Actions Ubuntu 24.04: Temurin 17, Spark 4.0.0 `spark-4.0.0-bin-hadoop3-connect`, independent `pyspark[connect]==4.0.0` client, `sc://127.0.0.1:15002`. The client does **not** use `local[*]` or pandas.

Server `--master local[2]` is a local Spark runtime behind the Connect protocol. It is not a multi-node cluster.

Pinned pair: **Spark 4.0.0** and **Delta Lake 4.0.x**. Delta Connect is still not-run.

## Architecture

```mermaid
---
config:
  look: handDrawn
  theme: neutral
---
flowchart TB
  analystNode[Analyst]
  approverNode[Human approver]
  apiNode[Python FastAPI 8773]
  goNode[Go control plane 8780]

  subgraph localBand[LOCAL measured]
    clientNode[Thin DataFrame client]
    planNode[Unresolved JSON plans]
    engineNode[Pandas plan engine]
    cdcNode[Idempotent CDC replay]
    bronzeNode[Bronze]
    silverNode[Silver]
    goldNode[Gold]
    leaseNode[Go job lease]
  end

  subgraph sparkBand[Spark Connect not-run]
    grpcNode[gRPC Spark Connect]
    jvmNode[Spark 4.0 server]
    deltaNode[Delta Connect 4.0]
    debeziumNode[Debezium Kafka]
    hanaNode[SAP HANA]
  end

  analystNode --> apiNode
  analystNode --> goNode
  approverNode --> apiNode
  approverNode --> goNode
  apiNode --> clientNode --> planNode --> engineNode
  engineNode --> bronzeNode --> silverNode --> goldNode
  apiNode --> cdcNode
  goNode --> leaseNode
  sparkBand -.->|Java absent never local star| clientNode
```

## Quick start

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m connect_lab.experiments
.\.venv\Scripts\python.exe spark\connect-client\remote_session.py
go test ./...
```

The Spark Connect client exits 2 when `SPARK_CONNECT_URL` is unset.

## What was run on this workstation

Python 3.12.10. Pytest **7 passed**. Go control-plane tests **ok**. Experiments duration **30.5015 ms**. Catalog checksum `27d1407a946458f77668d24aae2e9600baa7f7a7a34100c2175ff488608dbb7b`. Seed 59. Profile **small** (801 orders, 1600 events). Planned 9,660,000-row profile was not generated.

| Measurement | Value |
| --- | --- |
| Silver orders | 800 |
| Dirty bronze dropped | 1 |
| Gold regions | na / eu / apac |
| CDC duplicate replays ignored | 10 |
| Lost committed changes | 0 |
| Spark Connect Windows host | not-run (no JDK) |
| Spark Connect GitHub Actions | **ran** run `47766123593`: `pyspark.sql.connect.session`, 1e6 rows, sum(id) matched, 4251.6645 ms |
| Go lease | analyst forbidden, approver leased |
| Unapproved purge | blocked |
| FinOps | illustrative $16 compute + $0.023 storage + $0.009 egress on 1 GB / 1 h |
| Release | **NO-GO** |

## Module status

| Module | Evidence |
| --- | --- |
| Spark Connect client/server | **Level 2 on Actions**: JVM `SparkConnectServer` on 15002, remote PySpark, 1M rows. See [reports/real_spark_connect.json](reports/real_spark_connect.json) |
| Heterogeneous connectors | File/REST/synthetic SAP fixtures |
| CDC | Synthetic LSN replay; Debezium not-run |
| Go control plane | Implemented and tested |
| Java Spring Boot API | Source stub; JDK absent |
| Lakehouse bronze/silver/gold | Local engine |
| Spark internals experiments | not-run |
| Lifecycle purge | Approval gate |
| Governance | Lab RBAC |
| FinOps | Assumptions, not invoices |
| AI-ready products | Heuristic quality notes |
| Agentic ops | Read-only |

## Honesty limits

- Windows: no JDK, no local Spark Connect server.
- Actions: Spark Connect **did** run (run `47766123593`). Spark UI HTML was not captured in that run. Pytest in that run failed until pytest was added to the workflow.
- Docker, Kafka, Debezium, Delta Connect, HANA, and multi-node Spark remain not-run.
- SAP HANA and S/4 extracts are `simulated_not_hana`.
- 300 planned qualification tests are a plan, not a passing count.

## License

MIT for original lab code.
