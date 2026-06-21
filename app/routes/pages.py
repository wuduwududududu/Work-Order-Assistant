import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.ticket import Ticket


templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))
router = APIRouter()


@router.get("/")
@router.get("/tickets/new")
def ticket_form_page(request: Request):
    return templates.TemplateResponse(request, "ticket_form.html", {"error": None})


@router.get("/tickets")
def ticket_list_page(
    request: Request,
    category: str = Query(default=""),
    needs_escalation: str = Query(default=""),
    db: Session = Depends(get_db),
):
    query = db.query(Ticket)
    if category:
        query = query.filter(Ticket.category == category)
    if needs_escalation in {"true", "false"}:
        query = query.filter(Ticket.needs_escalation == (needs_escalation == "true"))
    tickets = query.order_by(Ticket.created_at.desc()).all()
    return templates.TemplateResponse(
        request,
        "ticket_list.html",
        {
            "tickets": tickets,
            "category": category,
            "needs_escalation": needs_escalation,
        },
    )


@router.get("/tickets/{ticket_id}")
def ticket_detail_page(request: Request, ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="未找到对应工单")
    return templates.TemplateResponse(
        request,
        "ticket_detail.html",
        {
            "ticket": ticket,
            "tags": json.loads(ticket.tags or "[]"),
        },
    )
