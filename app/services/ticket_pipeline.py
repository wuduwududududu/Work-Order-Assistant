from app.schemas.ticket import TicketAnalysisResult, TicketCreate
from app.services.advisor import normalize_suggestion, normalize_tags
from app.services.classifier import normalize_category
from app.services.extractor import clean_text, normalize_escalation, normalize_urgency


def analyze_ticket(ticket: TicketCreate, client) -> TicketAnalysisResult:
    raw = client.analyze_ticket(ticket)
    return TicketAnalysisResult(
        category=normalize_category(clean_text(raw.get("category"))),
        customer_name=clean_text(raw.get("customer_name")),
        product_name=clean_text(raw.get("product_name")),
        issue_summary=clean_text(raw.get("issue_summary")),
        error_details=clean_text(raw.get("error_details")),
        urgency=normalize_urgency(clean_text(raw.get("urgency"))),
        needs_escalation=normalize_escalation(raw.get("needs_escalation")),
        tags=normalize_tags(raw.get("tags")),
        suggestion=normalize_suggestion(raw.get("suggestion")),
    )
