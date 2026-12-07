import os

import pytest


@pytest.mark.spark_connect
def test_real_spark_connect_session_and_counts() -> None:
    url = os.environ.get("SPARK_CONNECT_URL", "")
    if not url.startswith("sc://"):
        pytest.skip("SPARK_CONNECT_URL unset; Windows host does not run the JVM Spark Connect server")
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F

    spark = SparkSession.builder.remote(url).appName("connect-pytest").getOrCreate()
    try:
        assert type(spark).__module__.startswith("pyspark.sql.connect")
        rows = 100_000
        df = spark.range(0, rows, 1, 4).withColumn("region", F.col("id") % 10)
        assert df.count() == rows
        assert spark.sql(f"SELECT COUNT(*) AS c FROM RANGE({rows})").collect()[0]["c"] == rows
    finally:
        spark.stop()
