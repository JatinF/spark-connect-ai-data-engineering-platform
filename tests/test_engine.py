from connect_lab import LOCAL_ENGINE
from connect_lab.client import LocalSession
from connect_lab.engine import medallion
from connect_lab.spark_connect import connect_remote


def test_medallion_drops_dirty(catalog) -> None:
    layers = medallion(catalog)
    assert layers["bronze_orders"] == 801
    assert layers["silver_orders"] == 800
    assert layers["dropped_dirty"] == 1
    assert {row["region"] for row in layers["gold_regions"]} == {"apac", "eu", "na"}


def test_client_is_not_spark_connect(catalog) -> None:
    session = LocalSession(catalog)
    out = session.table("bronze_orders").filter_amount_gt(0).group_sum("region").collect()
    assert out["engine"] == LOCAL_ENGINE
    assert out["spark_connect"] == "not-run"
    assert out["n"] == 3
    remote = connect_remote()
    assert remote["status"] == "not-run"
    assert "mock" in remote["reason"].lower() or "absent" in remote["reason"].lower()
