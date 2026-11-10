from app.main import admin_panel_page


def test_admin_panel_exposes_customer_support_workspace():
    response = admin_panel_page()
    assert response.status_code == 200
    html = response.body.decode("utf-8")
    assert 'data-page="support"' in html
    assert "async function support()" in html
    assert "openTicket" in html
    assert "replyTicket" in html
    assert "saveTicketStatus" in html
