from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from connect_lab.api import create_app
from connect_lab.generate import build_catalog


@pytest.fixture(scope="session")
def catalog():
    return build_catalog()


@pytest.fixture
def client(tmp_path: Path):
    with TestClient(create_app(tmp_path / "api.db")) as test_client:
        yield test_client


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}
