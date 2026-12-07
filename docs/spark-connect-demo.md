# Spark Connect demonstration

Genuine Spark Connect means a JVM server process and a separate Python client using `SparkSession.builder.remote("sc://...")`.

The Windows build host has no JDK. Spark Connect executed on GitHub Actions run `47766123593` (Temurin 17.0.21.1, Spark 4.0.0 `spark-4.0.0-bin-hadoop3-connect`, `pyspark.sql.connect.session`, 1,000,000 rows, 4251.6645 ms).

```bash
export SPARK_HOME=.../spark-4.0.0-bin-hadoop3-connect
export JAVA_HOME=...
export SPARK_CONNECT_URL=sc://127.0.0.1:15002
bash scripts/start_spark_connect.sh
python spark/connect-client/real_spark_connect.py
```

The client refuses to start if `SPARK_CONNECT_URL` does not begin with `sc://`. It does not call `master("local[*]")`.

Server `--master local[2]` is Spark's local execution mode. It proves the remote protocol. It does not prove a multi-node cluster.

Delta Connect, Kafka, Debezium, SAP HANA, and Kubernetes stay not-run until those processes exist.
