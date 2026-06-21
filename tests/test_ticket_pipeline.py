from app.schemas.ticket import TicketAnalysisResult, TicketCreate
from app.services.advisor import normalize_suggestion, normalize_tags
from app.services.classifier import normalize_category, normalize_priority
from app.services.extractor import normalize_escalation, normalize_urgency
from app.services.ticket_pipeline import analyze_ticket


def test_analysis_normalization_applies_fallbacks():
    result = TicketAnalysisResult(
        category=normalize_category("不确定"),
        customer_name="",
        product_name="",
        issue_summary="",
        error_details="",
        urgency=normalize_urgency("urgent-now"),
        needs_escalation=normalize_escalation("YES"),
        tags=normalize_tags("安装失败"),
        suggestion=normalize_suggestion(""),
    )

    assert result.category == "其他"
    assert result.urgency == "medium"
    assert result.needs_escalation is True
    assert result.tags == []
    assert result.suggestion == "建议人工进一步确认处理方案"
    assert normalize_priority("P0") == "high"


class FakeClient:
    def analyze_ticket(self, ticket: TicketCreate) -> dict:
        return {
            "category": "安装部署",
            "customer_name": "上海某客户",
            "product_name": "FaceWord 企业版",
            "issue_summary": "安装后无法启动",
            "error_details": "提示端口占用",
            "urgency": "high",
            "needs_escalation": True,
            "tags": ["安装失败", "端口冲突"],
            "suggestion": "建议检查 8080 端口占用，如未解决则升级二线",
        }


def test_analyze_ticket_returns_normalized_result():
    ticket = TicketCreate(title="安装失败", content="服务启动时报端口占用")

    result = analyze_ticket(ticket, FakeClient())

    assert result.category == "安装部署"
    assert result.customer_name == "上海某客户"
    assert result.urgency == "high"
    assert result.needs_escalation is True
    assert result.tags == ["安装失败", "端口冲突"]
