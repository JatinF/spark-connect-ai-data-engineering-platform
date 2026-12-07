from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from connect_lab import NOTICE, __version__
from connect_lab.agent import ask
from connect_lab.client import LocalSession
from connect_lab.connectors import discover
from connect_lab.engine import medallion
from connect_lab.errors import LabError
from connect_lab.finops import estimate
from connect_lab.generate import build_catalog
from connect_lab.governance import Store, require_actor
from connect_lab.hardware import status as gate_status
from connect_lab.lifecycle import approve, propose
from connect_lab.plans import plan_fingerprint
from connect_lab.quality import score
from connect_lab.spark_connect import connect_remote


class AskIn(BaseModel):
    table: str = Field(default="bronze_orders")
    min_amount: int = 0
    group: str = "region"


class QuestionIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


def create_app(db_path: Path | None = None) -> FastAPI:
    catalog = build_catalog()
    session = LocalSession(catalog)
    store = Store(db_path or Path("var/connect.db"))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        store.close()

    app = FastAPI(title="Spark Connect AI Data Engineering Lab", version=__version__, lifespan=lifespan)

    def actor_from(request: Request) -> dict:
        header = request.headers.get("authorization", "")
        if not header.lower().startswith("bearer "):
            raise HTTPException(status_code=401, detail="lab bearer token required")
        try:
            return require_actor(header.split(" ", 1)[1].strip())
        except LabError as exc:
            raise HTTPException(status_code=401, detail=exc.message) from exc

    @app.get("/health/live")
    def live() -> dict:
        return {"status": "live", "notice": NOTICE}

    @app.get("/health/ready")
    def ready() -> dict:
        return {"status": "ready", "notice": NOTICE, "checksum": catalog.checksum}

    @app.get("/api/v1/gates")
    def gates() -> dict:
        return gate_status()

    @app.get("/api/v1/spark-connect")
    def spark_connect() -> dict:
        return connect_remote()

    @app.get("/api/v1/medallion")
    def layers() -> dict:
        return medallion(catalog)

    @app.get("/api/v1/quality")
    def quality() -> dict:
        return score(catalog)

    @app.post("/api/v1/query")
    def query(body: AskIn, request: Request) -> dict:
        actor_from(request)
        frame = session.table(body.table).filter_amount_gt(body.min_amount).group_sum(body.group)
        return frame.collect()

    @app.post("/api/v1/jobs")
    def jobs(body: AskIn, request: Request) -> dict:
        actor = actor_from(request)
        frame = session.table(body.table).filter_amount_gt(body.min_amount)
        job = store.draft(actor, plan_fingerprint(frame.plan))
        return job

    @app.get("/api/v1/connectors")
    def connectors() -> dict:
        return {"notice": NOTICE, "items": discover(catalog)}

    @app.get("/api/v1/finops/costs")
    def costs() -> dict:
        return estimate()

    @app.post("/api/v1/assistant")
    def assistant(body: QuestionIn, request: Request) -> dict:
        actor_from(request)
        return ask(catalog, body.question)

    @app.post("/api/v1/lifecycle/purge-proposals")
    def purge(request: Request) -> dict:
        actor = actor_from(request)
        return propose(actor, "bronze_orders")

    @app.post("/api/v1/lifecycle/purge-proposals/{proposal_id}/approve")
    def purge_ok(proposal_id: str, request: Request) -> dict:
        actor = actor_from(request)
        try:
            return approve(actor, {"id": proposal_id, "dataset": "bronze_orders", "status": "pending_approval"})
        except LabError as exc:
            raise HTTPException(status_code=403, detail={"error": exc.code, "message": exc.message}) from exc

    @app.post("/api/v1/jobs/{job_id}/decision")
    def decide(job_id: int, request: Request) -> dict:
        actor = actor_from(request)
        try:
            return store.approve_run(actor, job_id)
        except LabError as exc:
            status = 403 if exc.code == "permission_denied" else 404 if exc.code == "not_found" else 409
            raise HTTPException(status_code=status, detail={"error": exc.code, "message": exc.message}) from exc

    return app
