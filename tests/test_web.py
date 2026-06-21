from app.models.ticket import Ticket
from app.services.integrations import export_tickets_placeholder


def test_ticket_model_contains_required_columns():
    column_names = {column.name for column in Ticket.__table__.columns}

    assert Ticket.__tablename__ == "tickets"
    assert {"title", "content", "category", "needs_escalation", "suggestion"}.issubset(column_names)
    assert Ticket.status.default.arg == "new"


def test_health_endpoint_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_post_tickets_creates_ticket_record(client, monkeypatch):
    from app import main as main_module

    class FakeClient:
        def analyze_ticket(self, ticket):
            return {
                "category": "权限账号",
                "customer_name": "李雷",
                "product_name": "FaceWord SaaS",
                "issue_summary": "账号无法登录",
                "error_details": "提示无权限",
                "urgency": "medium",
                "needs_escalation": False,
                "tags": ["登录失败"],
                "suggestion": "建议先核对账号权限和租户配置",
            }

    monkeypatch.setattr(main_module, "build_llm_client", lambda: FakeClient())

    response = client.post(
        "/tickets",
        data={
            "title": "账号登录失败",
            "content": "客户反馈登录后提示无权限",
            "source": "web",
            "contact": "李雷",
            "submitted_priority": "P2",
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert "/tickets/" in response.headers["location"]


def test_ticket_pages_render_form_list_and_detail(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "AI 工单运营助手" in response.text

    list_response = client.get("/tickets")
    assert list_response.status_code == 200

    detail_response = client.get("/tickets/999999")
    assert detail_response.status_code == 404


def test_ticket_creation_failure_shows_clear_message(client, monkeypatch):
    from app import main as main_module

    class FailingClient:
        def analyze_ticket(self, ticket):
            raise RuntimeError("upstream failed")

    monkeypatch.setattr(main_module, "build_llm_client", lambda: FailingClient())

    response = client.post(
        "/tickets",
        data={"title": "坏工单", "content": "坏内容", "source": "web", "contact": "", "submitted_priority": "P1"},
    )

    assert response.status_code == 200
    assert "AI 处理失败，请稍后重试" in response.text


def test_export_placeholder_exposes_future_extension_message():
    result = export_tickets_placeholder()

    assert result["status"] == "not_implemented"
    assert "CSV" in result["message"]
