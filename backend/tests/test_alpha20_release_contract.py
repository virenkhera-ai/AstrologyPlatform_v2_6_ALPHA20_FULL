from pathlib import Path

from app.main import API_VERSION


ROOT = Path(__file__).resolve().parents[2]


def test_api_reports_alpha20_release_version():
    assert API_VERSION == "2.6.0-alpha.20"


def test_playwright_admin_e2e_is_wired_into_ci():
    spec = ROOT / "e2e" / "admin-panel.spec.cjs"
    workflow = ROOT / ".github" / "workflows" / "alpha20-ci.yml"
    assert spec.exists()
    source = spec.read_text(encoding="utf-8")
    assert "Invalid admin credentials" in source
    assert "nav button[data-page=\"customers\"]" in source
    assert "nav button[data-page=\"plans\"]" in source
    assert "#logout" in source
    config = workflow.read_text(encoding="utf-8")
    assert "admin-browser-e2e:" in config
    assert "node e2e/admin-panel.spec.cjs" in config
