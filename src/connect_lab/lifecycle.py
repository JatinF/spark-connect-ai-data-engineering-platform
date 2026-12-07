"""Retention purge proposals. Physical delete waits for an approver."""

from __future__ import annotations

from connect_lab.errors import LabError


def propose(actor: dict, dataset: str) -> dict:
    return {"id": "purge-1", "dataset": dataset, "status": "pending_approval", "actor": actor["subject_id"]}


def approve(actor: dict, proposal: dict) -> dict:
    if actor["role"] != "approver":
        raise LabError("permission_denied", "unapproved purge is refused")
    return {**proposal, "status": "approved_not_executed_on_shared_storage"}
