# Spark Connect AI Data Engineering Platform

SAP-targeted flagship: enterprise replication engine using a Spark Connect-shaped client, a Go control plane, synthetic CDC, and a lakehouse path. Records are fixtures. Nothing here is an SAP landscape, a HANA table, or a customer order.

`SYNTHETIC_CONNECT_NOT_A_SPARK_CLUSTER`

Published tree: [https://github.com/JatinF/spark-connect-ai-data-engineering-platform](https://github.com/JatinF/spark-connect-ai-data-engineering-platform)

Java and `spark-submit` are absent on this host. Apache Spark Connect gRPC is **not-run**. The Python client **never** falls back to `local[*]`. The local engine is pandas over unresolved JSON plans.

Pinned docs pair: **Spark 4.0.x** and **Delta Lake 4.0.x**. Those packages are not installed here.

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
| Spark Connect on this Windows host | not-run (no JDK). Client refuses `local[*]` |
| Spark Connect on GitHub Actions | Workflow `spark-connect-integration.yml` (Temurin 17, Spark 4.0.0). Numbers land in `reports/` only after that job succeeds |
| Go lease | analyst forbidden, approver leased |
| Unapproved purge | blocked |
| FinOps | illustrative $16 compute + $0.023 storage + $0.009 egress on 1 GB / 1 h |
| Release | **NO-GO** |

## Module status

| Module | This host |
| --- | --- |
| Spark Connect client/server | Client gate implemented; gRPC not-run |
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

- No Java, Docker, Kafka, Debezium, Delta, HANA, or Spark Connect server.
- SAP HANA and S/4 extracts are `simulated_not_hana`.
- 300 planned qualification tests are a plan, not a passing count.

## License

MIT for original lab code.
