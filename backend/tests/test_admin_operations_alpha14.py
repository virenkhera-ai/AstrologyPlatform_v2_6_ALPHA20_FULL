import json
from unittest.mock import Mock
from datetime import datetime, timezone, timedelta
import pytest
from fastapi import HTTPException
from app.api.admin_auth import CustomRoleInput, ALLOWED_PERMISSION_CODES
from app.api.admin_operations import worker_status


def test_custom_role_rejects_unknown_permissions():
    with pytest.raises(Exception):
        CustomRoleInput(code="CUSTOM_EDITOR", display_name="Editor", permissions=["root.access"])


def test_custom_role_permission_catalog_is_allowlisted():
    assert "workers.read" in ALLOWED_PERMISSION_CODES
    assert "*" not in ALLOWED_PERMISSION_CODES


def test_worker_status_marks_recent_heartbeat_online():
    now = datetime.now(timezone.utc)
    row = Mock(worker_name="marketing", last_seen_at=now,
               last_batch_at=now, last_processed=4, last_error_code=None)
    db = Mock()
    db.scalars.return_value.all.return_value = [row]
    result = worker_status(db)
    assert result["workers"][0]["status"] == "ONLINE"
    assert result["workers"][0]["last_processed"] == 4


def test_worker_status_marks_old_heartbeat_stale():
    old = datetime.now(timezone.utc) - timedelta(minutes=5)
    row = Mock(worker_name="marketing", last_seen_at=old,
               last_batch_at=old, last_processed=0, last_error_code=None)
    db = Mock()
    db.scalars.return_value.all.return_value = [row]
    result = worker_status(db)
    assert result["workers"][0]["status"] == "STALE"
