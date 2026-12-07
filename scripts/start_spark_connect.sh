#!/usr/bin/env bash
set -euo pipefail
# Starts a JVM Spark Connect server. Client must use SPARK_CONNECT_URL=sc://127.0.0.1:15002
: "${SPARK_HOME:?set SPARK_HOME to a Spark 4.0.0 distribution}"
: "${JAVA_HOME:?set JAVA_HOME to JDK 17+}"
export SPARK_NO_DAEMONIZE="${SPARK_NO_DAEMONIZE:-1}"
exec "${SPARK_HOME}/sbin/start-connect-server.sh" --wait \
  --master "local[2]" \
  --name "lab-spark-connect" \
  --conf spark.connect.grpc.binding.address=127.0.0.1 \
  --conf spark.connect.grpc.binding.port=15002
