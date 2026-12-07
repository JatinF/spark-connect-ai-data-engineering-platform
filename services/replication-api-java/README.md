# Java replication API

Spring Boot 3 / Java 21 service is **architected** here. `java` is absent on the Windows build host, so JUnit did not run locally.

CI may compile when the workflow installs Temurin 21. Endpoints specified by the SAP lab:

`POST/GET /api/v1/connectors`, replications pause/resume/cancel, reconciliation, finops costs, lifecycle purge proposals.

The Java service owns configuration APIs. The Go service owns job leases. Spark Connect remains a separate process.
