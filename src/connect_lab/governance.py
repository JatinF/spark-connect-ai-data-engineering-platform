from __future__ import annotations

import sqlite3
from pathlib import Path

from connect_lab.errors import LabError

ACTORS = {
    "lab-analyst": {"subject_id": "lab-analyst", "role": "analyst"},
    "lab-engineer": {"subject_id": "lab-engineer", "role": "engineer"},
    "lab-approver": {"subject_id": "lab-approver", "role": "approver"},
}


def require_actor(token: str) -> dict:
    if token not in ACTORS:
        raise LabError("unknown_actor", "unknown lab token")
    return ACTORS[token]


class Store:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, actor TEXT, plan_id TEXT, status TEXT)"
        )
        self.conn.commit()

    def draft(self, actor: dict, plan_id: str) -> dict:
        cur = self.conn.execute(
            "INSERT INTO jobs(actor, plan_id, status) VALUES (?,?,?)",
            (actor["subject_id"], plan_id, "pending_approval"),
        )
        self.conn.commit()
        return {"id": cur.lastrowid, "status": "pending_approval", "plan_id": plan_id}

    def approve_run(self, actor: dict, job_id: int) -> dict:
        if actor["role"] != "approver":
            raise LabError("permission_denied", "only lab-approver can run a write job")
        row = self.conn.execute("SELECT id, status FROM jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise LabError("not_found", "job missing")
        if row[1] != "pending_approval":
            raise LabError("conflict", "job is not pending")
        self.conn.execute("UPDATE jobs SET status=? WHERE id=?", ("ran", job_id))
        self.conn.commit()
        return {"id": job_id, "status": "ran"}

    def close(self) -> None:
        self.conn.close()
