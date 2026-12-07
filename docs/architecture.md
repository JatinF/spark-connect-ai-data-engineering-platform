# Architecture

Spark Connect's differentiator is a thin client that sends unresolved logical plans over gRPC to a Spark server. This lab implements that split in JSON in-process and **does not** open `sc://`. Java is absent, so the JVM Spark Connect server is not-run.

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

Pinned docs pair: Spark 4.0.x and Delta Lake 4.0.x. Those packages are not installed here.
