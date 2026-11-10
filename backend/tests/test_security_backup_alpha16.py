import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

def test_health_response_has_security_headers_and_no_admin_cache():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"

def test_admin_page_is_not_cached():
    client = TestClient(app)
    response = client.get("/admin")
    assert response.status_code == 200
    assert "no-store" in response.headers["cache-control"]
    assert response.headers["pragma"] == "no-cache"

def test_sqlite_backup_creates_integrity_checked_backup_and_manifest(tmp_path):
    source = tmp_path / "source.db"
    connection = sqlite3.connect(source)
    connection.execute("CREATE TABLE sample (id INTEGER PRIMARY KEY, value TEXT)")
    connection.execute("INSERT INTO sample(value) VALUES ('preserve-me')")
    connection.commit()
    connection.close()
    target = tmp_path / "backup.db"
    env = os.environ.copy()
    env["DATABASE_URL"] = f"sqlite:///{source}"
    script = Path("ops/create_backup.py")
    result = subprocess.run([sys.executable, str(script), "--output", str(target)],
                            env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    manifest = json.loads(Path(str(target) + ".manifest.json").read_text())
    assert manifest["database_type"] == "sqlite"
    assert manifest["restore_tested"] is False
    check = sqlite3.connect(target)
    assert check.execute("SELECT value FROM sample").fetchone()[0] == "preserve-me"
    check.close()

def test_backup_refuses_to_overwrite_existing_file(tmp_path):
    target = tmp_path / "backup.db"
    target.write_bytes(b"keep")
    env = os.environ.copy()
    env["DATABASE_URL"] = "sqlite:///missing.db"
    result = subprocess.run([sys.executable, "ops/create_backup.py", "--output", str(target)],
                            env=env, capture_output=True, text=True)
    assert result.returncode != 0
    assert target.read_bytes() == b"keep"


def test_admin_api_responses_are_not_cacheable_even_when_unauthorized():
    client = TestClient(app)
    response = client.get("/api/v1/admin/operations/payments")
    assert response.status_code == 401
    assert "no-store" in response.headers.get("cache-control", "")
    assert response.headers.get("pragma") == "no-cache"
    assert response.headers.get("content-security-policy")
