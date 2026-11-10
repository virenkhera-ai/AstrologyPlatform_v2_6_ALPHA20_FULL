from app.api.admin_auth import _password_hash, _verify_password, ROLE_DEFAULTS


def test_admin_password_hash_is_salted_and_verifiable():
    first = _password_hash("A-very-strong-admin-password")
    second = _password_hash("A-very-strong-admin-password")
    assert first != second
    assert _verify_password("A-very-strong-admin-password", first)
    assert not _verify_password("wrong-password", first)


def test_admin_roles_have_separate_permission_sets():
    assert "*" in ROLE_DEFAULTS["SUPER_ADMIN"]
    assert "payments.refund" in ROLE_DEFAULTS["FINANCE"]
    assert "marketing.manage" in ROLE_DEFAULTS["MARKETING"]
    assert "payments.refund" not in ROLE_DEFAULTS["SUPPORT"]


def test_admin_password_hash_rejects_malformed_hash():
    assert not _verify_password("anything", "not-a-valid-hash")


def test_admin_status_input_requires_boolean():
    from pydantic import ValidationError
    from app.api.admin_auth import AdminStatusInput
    import pytest
    assert AdminStatusInput(is_active=False).is_active is False
    with pytest.raises(ValidationError):
        AdminStatusInput(is_active="not-a-bool")
