# Reports

`real_spark_connect.json` and `query_plan.txt` are written by a live Spark Connect run.

First measured Connect run: GitHub Actions `47766123593` on ubuntu-24.04, Temurin 17.0.21.1, Spark 4.0.0. Session module `pyspark.sql.connect.session`. 1,000,000 rows, `correct: true`, 4251.6645 ms. Server bound `127.0.0.1:15002`. The pytest step in that run failed because pytest was not installed; the DataFrame job had already finished. Spark UI HTML was not captured in that run.

Do not copy pandas `benchmarks/latest.json` numbers into this folder.
