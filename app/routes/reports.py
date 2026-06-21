from datetime import date
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.ticket import Ticket
from app.services.reporting import build_daily_report


templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))
router = APIRouter()


@router.get("/reports/daily")
def daily_report_page(request: Request, db: Session = Depends(get_db)):
    tickets = db.query(Ticket).all()
    report = build_daily_report(
        tickets,
        "今日工单运营整体平稳，请优先关注高优先级与升级类问题。",
    )
    return templates.TemplateResponse(
        request,
        "daily_report.html",
        {"report": report, "today": date.today()},
    )
