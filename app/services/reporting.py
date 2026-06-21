from collections import Counter

from app.schemas.report import DailyReportStats


def build_daily_report(tickets: list, summary_text: str) -> DailyReportStats:
    category_counts = Counter(ticket.category for ticket in tickets)
    top_issue_summaries = [
        issue
        for issue, _ in Counter(ticket.issue_summary for ticket in tickets if getattr(ticket, "issue_summary", "")).most_common(3)
    ]
    return DailyReportStats(
        total_tickets=len(tickets),
        category_counts=dict(category_counts),
        high_priority_count=sum(1 for ticket in tickets if ticket.normalized_priority == "high"),
        escalation_count=sum(1 for ticket in tickets if ticket.needs_escalation),
        top_issue_summaries=top_issue_summaries,
        summary_text=summary_text,
    )
