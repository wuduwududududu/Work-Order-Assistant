from types import SimpleNamespace

from app.services.reporting import build_daily_report


def test_build_daily_report_counts_categories_and_escalations():
    tickets = [
        SimpleNamespace(category="安装部署", normalized_priority="high", needs_escalation=True, issue_summary="安装失败"),
        SimpleNamespace(category="安装部署", normalized_priority="medium", needs_escalation=False, issue_summary="端口占用"),
        SimpleNamespace(category="权限账号", normalized_priority="high", needs_escalation=False, issue_summary="登录失败"),
    ]

    report = build_daily_report(tickets, "今日安装类问题较多")

    assert report.total_tickets == 3
    assert report.category_counts["安装部署"] == 2
    assert report.high_priority_count == 2
    assert report.escalation_count == 1
    assert report.summary_text == "今日安装类问题较多"
