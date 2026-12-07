from connect_lab.cdc import apply_idempotent, snapshot_events
from connect_lab.errors import LabError
from connect_lab.governance import require_actor
from connect_lab.lifecycle import approve, propose


def test_cdc_replay_is_idempotent(catalog) -> None:
    result = apply_idempotent(snapshot_events(catalog))
    assert result["lost_committed"] == 0
    assert result["duplicate_replays_ignored"] == 10
    assert result["rows"] == len(catalog.orders)


def test_purge_needs_approver() -> None:
    analyst = require_actor("lab-analyst")
    approver = require_actor("lab-approver")
    proposal = propose(analyst, "bronze")
    try:
        approve(analyst, proposal)
        raise AssertionError("analyst purged")
    except LabError as exc:
        assert exc.code == "permission_denied"
    assert approve(approver, proposal)["status"].startswith("approved")
