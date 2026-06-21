import json
from pathlib import Path

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate
from app.services.classifier import normalize_priority
from app.services.ticket_pipeline import analyze_ticket


templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))
router = APIRouter()


def create_ticket_record(db: Session, ticket_input: TicketCreate, analysis, raw_result: dict) -> Ticket:
    record = Ticket(
        title=ticket_input.title,
        content=ticket_input.content,
        source=ticket_input.source,
        contact=ticket_input.contact,
        submitted_priority=ticket_input.submitted_priority,
        normalized_priority=normalize_priority(ticket_input.submitted_priority),
        category=analysis.category,
        customer_name=analysis.customer_name,
        product_name=analysis.product_name,
        issue_summary=analysis.issue_summary,
        error_details=analysis.error_details,
        urgency=analysis.urgency,
        needs_escalation=analysis.needs_escalation,
        tags=json.dumps(analysis.tags, ensure_ascii=False),
        suggestion=analysis.suggestion,
        raw_llm_result=json.dumps(raw_result, ensure_ascii=False),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.post("/tickets")
def create_ticket(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    source: str = Form(""),
    contact: str = Form(""),
    submitted_priority: str = Form(""),
    db: Session = Depends(get_db),
):
    if not title.strip() or not content.strip():
        return templates.TemplateResponse(
            request,
            "ticket_form.html",
            {"error": "工单标题和正文不能为空"},
            status_code=200,
        )

    ticket_input = TicketCreate(
        title=title.strip(),
        content=content.strip(),
        source=source.strip(),
        contact=contact.strip(),
        submitted_priority=submitted_priority.strip(),
    )
    try:
        from app.main import build_llm_client

        client = build_llm_client()
        raw_result = client.analyze_ticket(ticket_input)

        class InlineClient:
            def analyze_ticket(self, _ticket: TicketCreate) -> dict:
                return raw_result

        analysis = analyze_ticket(ticket_input, InlineClient())
        record = create_ticket_record(db, ticket_input, analysis, raw_result)
    except Exception:
        return templates.TemplateResponse(
            request,
            "ticket_form.html",
            {"error": "AI 处理失败，请稍后重试"},
            status_code=200,
        )

    accepts_json = "application/json" in request.headers.get("accept", "")
    if accepts_json:
        return JSONResponse({"id": record.id, "category": record.category, "suggestion": record.suggestion})
    return RedirectResponse(url=f"/tickets/{record.id}", status_code=303)
