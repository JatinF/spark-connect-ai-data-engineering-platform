import os
import subprocess
import sys
from pathlib import Path


def test_connect_client_refuses_local_star() -> None:
    root = Path(__file__).resolve().parents[1]
    proc = subprocess.run(
        [sys.executable, str(root / "spark" / "connect-client" / "remote_session.py")],
        check=False,
        cwd=root,
        capture_output=True,
        text=True,
        env={**os.environ, "SPARK_CONNECT_URL": ""},
    )
    assert proc.returncode == 2
    assert "local[*]" in proc.stdout
    assert "not-run" in proc.stdout
