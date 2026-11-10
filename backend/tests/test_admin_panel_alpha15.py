from pathlib import Path


def test_admin_panel_exposes_role_and_worker_navigation():
    html = Path("app/web/admin_panel.html").read_text()
    assert 'data-page="roles"' in html
    assert 'data-page="workers"' in html


def test_admin_panel_role_editor_uses_backend_allowlisted_permissions():
    html = Path("app/web/admin_panel.html").read_text()
    assert "allowedPerms" in html
    assert "/admin/auth/roles" in html
    assert "System role cannot be edited" in html


def test_admin_panel_worker_screen_uses_heartbeat_endpoint_and_disclaimer():
    html = Path("app/web/admin_panel.html").read_text()
    assert "/admin/operations/workers" in html
    assert "Heartbeat Status" in html
    assert "provider connectivity" in html
