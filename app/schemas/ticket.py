from typing import Optional

from pydantic import BaseModel, Field


class TicketCreate(BaseModel):
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    source: str = ""
    contact: str = ""
    submitted_priority: str = ""


class TicketAnalysisResult(BaseModel):
    category: str
    customer_name: str = ""
    product_name: str = ""
    issue_summary: str = ""
    error_details: str = ""
    urgency: str = "medium"
    needs_escalation: bool = False
    tags: list[str] = Field(default_factory=list)
    suggestion: str = "建议人工进一步确认处理方案"


class TicketDetail(TicketAnalysisResult):
    id: int
    title: str
    content: str
    source: str = ""
    contact: str = ""
    submitted_priority: str = ""
    normalized_priority: str = "medium"
    status: str = "new"
    created_at: Optional[str] = None
