import os
import tempfile

# Set env BEFORE app imports (config + engine are built at import time).
_tmp_db = os.path.join(tempfile.gettempdir(), "mindmap_test.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db}"
os.environ["JWT_SECRET"] = "test-secret"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import auth, config, database, main, models  # noqa: E402
from app.auth import hash_password  # noqa: E402

# Single login password for the whole suite (settings is cached).
_settings = config.get_settings()
_settings.app_password_hash = hash_password("test123")
auth.settings = _settings


@pytest.fixture
def client():
    # Fresh schema per test on the app's own engine (keeps FK pragma listener).
    models.Base.metadata.drop_all(bind=database.engine)
    models.Base.metadata.create_all(bind=database.engine)
    with TestClient(main.app) as c:
        yield c


@pytest.fixture
def auth_headers(client):
    r = client.post("/api/auth/login", json={"password": "test123"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}
