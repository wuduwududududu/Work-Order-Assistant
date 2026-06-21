from pydantic import BaseModel, Field


class DailyReportStats(BaseModel):
    total_tickets: int
    category_counts: dict[str, int] = Field(default_factory=dict)
    high_priority_count: int
    escalation_count: int
    top_issue_summaries: list[str] = Field(default_factory=list)
    summary_text: str
