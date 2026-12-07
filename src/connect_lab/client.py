"""Thin Connect-shaped client. Does not open sc:// or gRPC."""

from __future__ import annotations

from connect_lab import SPARK_CONNECT_ENDPOINT
from connect_lab.engine import execute
from connect_lab.generate import Catalog
from connect_lab.plans import aggregate, filter_gt, project, scan


class LocalSession:
    def __init__(self, catalog: Catalog) -> None:
        self.catalog = catalog
        self.remote = SPARK_CONNECT_ENDPOINT
        self.transport = "in_process_json_not_grpc"

    def table(self, name: str) -> Frame:
        return Frame(self, scan(name))


class Frame:
    def __init__(self, session: LocalSession, plan: dict) -> None:
        self.session = session
        self.plan = plan

    def filter_amount_gt(self, value: int) -> Frame:
        return Frame(self.session, filter_gt(self.plan, "amount_cents", value))

    def select(self, *columns: str) -> Frame:
        return Frame(self.session, project(self.plan, list(columns)))

    def group_sum(self, *keys: str, metric: str = "amount_cents") -> Frame:
        return Frame(self.session, aggregate(self.plan, list(keys), metric))

    def collect(self) -> dict:
        return execute(self.session.catalog, self.plan)
