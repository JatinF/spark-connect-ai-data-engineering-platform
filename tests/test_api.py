from tests.conftest import auth


def test_query_and_approval(client) -> None:
    assert client.post("/api/v1/query", json={}).status_code == 401
    queried = client.post("/api/v1/query", headers=auth("lab-analyst"), json={"table": "bronze_orders"})
    assert queried.status_code == 200
    body = queried.json()
    assert body["spark_connect"] == "not-run"
    job = client.post("/api/v1/jobs", headers=auth("lab-analyst"), json={})
    job_id = job.json()["id"]
    blocked = client.post(f"/api/v1/jobs/{job_id}/decision", headers=auth("lab-analyst"))
    assert blocked.status_code == 403
    ok = client.post(f"/api/v1/jobs/{job_id}/decision", headers=auth("lab-approver"))
    assert ok.status_code == 200
    gates = client.get("/api/v1/gates").json()
    assert gates["spark-connect-grpc"] == "not-run"
    assert gates["credentials_sent"] == "false"
    remote = client.get("/api/v1/spark-connect").json()
    assert remote["status"] == "not-run"
