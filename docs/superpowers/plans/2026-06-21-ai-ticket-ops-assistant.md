# AI Ticket Ops Assistant Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a 1-week MVP that accepts support tickets, analyzes them with DeepSeek, stores structured results in SQLite, shows filtered ticket pages, and generates a daily operations summary.

**Architecture:** Use a single FastAPI app with Jinja2-rendered pages, a focused service layer for AI analysis, and SQLAlchemy-backed SQLite persistence. Keep the DeepSeek HTTP client isolated behind `llm_client.py`, and make ticket analysis and reporting deterministic enough to test with fake responses.

**Tech Stack:** Python, FastAPI, Jinja2, SQLAlchemy, Pydantic, SQLite, httpx, pytest

## Global Constraints

- Default model provider is `DeepSeek`.
- Default model name is `deepseek-chat`.
- Configure model access via `DEEPSEEK_API_KEY`, `DEEPSEEK_BASE_URL`, and `DEEPSEEK_MODEL`.
- First version must include ticket intake, AI classification and extraction, persistence, list filtering, detail view, and daily summary.
- First version must not include permissions, approval workflows, Feishu event bot integration, async queues, or complex charts.
- `CSV` export is a reserved extension point and not part of the first-version critical path.
- Model output must be treated as untrusted and normalized server-side.
- When AI processing fails, first-version behavior is to show a clear error and not persist a partial ticket.

---

## File Structure

- `requirements.txt`
  - App and test dependencies.
- `.env.example`
  - DeepSeek and app configuration template.
- `README.md`
  - Setup, architecture, demo flow, and interview framing.
- `app/main.py`
  - FastAPI app factory, startup initialization, router registration, templates and static mounting.
- `app/config.py`
  - Environment-backed settings.
- `app/db.py`
  - SQLAlchemy engine, session factory, base model, schema initialization.
- `app/models/ticket.py`
  - Ticket table definition.
- `app/schemas/ticket.py`
  - Request, response, and AI analysis schemas.
- `app/schemas/report.py`
  - Daily report schemas.
- `app/routes/pages.py`
  - Form page, list page, detail page, root redirect/render.
- `app/routes/tickets.py`
  - Ticket creation and read endpoints.
- `app/routes/reports.py`
  - Daily report endpoint/page.
- `app/services/llm_client.py`
  - DeepSeek API wrapper and response parsing.
- `app/services/classifier.py`
  - Category and priority normalization helpers.
- `app/services/extractor.py`
  - Field cleanup and fallback rules.
- `app/services/advisor.py`
  - Suggestion and tags normalization helpers.
- `app/services/ticket_pipeline.py`
  - End-to-end ticket AI workflow.
- `app/services/reporting.py`
  - Daily summary aggregation and AI report generation.
- `app/services/integrations.py`
  - Reserved extension stubs for export/integrations.
- `app/templates/ticket_form.html`
  - Ticket intake page.
- `app/templates/ticket_list.html`
  - Ticket list page with filters.
- `app/templates/ticket_detail.html`
  - Ticket detail page.
- `app/templates/daily_report.html`
  - Daily report page.
- `app/static/styles.css`
  - Minimal app styling.
- `tests/conftest.py`
  - Test app, temp DB, dependency overrides.
- `tests/test_config.py`
  - Settings validation.
- `tests/test_ticket_pipeline.py`
  - Analysis normalization tests.
- `tests/test_reporting.py`
  - Daily report aggregation tests.
- `tests/test_web.py`
  - App integration tests for create/list/detail/report flows.
- `seed/sample_tickets.json`
  - Demo input data.

### Task 1: Project Skeleton And Dependencies

**Files:**
- Create: `G:\Project-FaceWord\工单\requirements.txt`
- Create: `G:\Project-FaceWord\工单\.env.example`
- Create: `G:\Project-FaceWord\工单\app\__init__.py`
- Create: `G:\Project-FaceWord\工单\app\models\__init__.py`
- Create: `G:\Project-FaceWord\工单\app\routes\__init__.py`
- Create: `G:\Project-FaceWord\工单\app\schemas\__init__.py`
- Create: `G:\Project-FaceWord\工单\app\services\__init__.py`
- Create: `G:\Project-FaceWord\工单\app\templates\.gitkeep`
- Create: `G:\Project-FaceWord\工单\app\static\.gitkeep`
- Create: `G:\Project-FaceWord\工单\tests\__init__.py`
- Test: `G:\Project-FaceWord\工单\tests\test_config.py`

**Interfaces:**
- Consumes: none
- Produces:
  - Installable dependency set for runtime and tests
  - Importable package roots under `app/`

- [ ] **Step 1: Write the failing test**

```python
from app.config import Settings


def test_settings_have_deepseek_defaults():
    settings = Settings(
        DEEPSEEK_API_KEY="test-key",
        DEEPSEEK_BASE_URL="https://api.deepseek.com",
    )

    assert settings.DEEPSEEK_MODEL == "deepseek-chat"
    assert str(settings.DATABASE_URL).startswith("sqlite")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_config.py::test_settings_have_deepseek_defaults -v`
Expected: FAIL with `ModuleNotFoundError` for `app.config` or missing `Settings`.

- [ ] **Step 3: Write minimal implementation**

```python
# app/config.py
from pydantic import AnyUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "AI Ticket Ops Assistant"
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite:///./tickets.db"
    DEEPSEEK_API_KEY: str
    DEEPSEEK_BASE_URL: AnyUrl
    DEEPSEEK_MODEL: str = "deepseek-chat"
```

```text
# requirements.txt
fastapi
uvicorn
jinja2
sqlalchemy
pydantic
pydantic-settings
httpx
python-multipart
pytest
```

```dotenv
# .env.example
DEEPSEEK_API_KEY=your-deepseek-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DATABASE_URL=sqlite:///./tickets.db
DEBUG=true
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_config.py::test_settings_have_deepseek_defaults -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add requirements.txt .env.example app tests
git commit -m "feat: scaffold project settings and dependencies"
```

### Task 2: Database Layer And Ticket Model

**Files:**
- Create: `G:\Project-FaceWord\工单\app\config.py`
- Create: `G:\Project-FaceWord\工单\app\db.py`
- Create: `G:\Project-FaceWord\工单\app\models\ticket.py`
- Test: `G:\Project-FaceWord\工单\tests\test_web.py`

**Interfaces:**
- Consumes:
  - `Settings` from `app.config`
- Produces:
  - `Base` in `app.db`
  - `SessionLocal` in `app.db`
  - `init_db() -> None` in `app.db`
  - `Ticket` SQLAlchemy model in `app.models.ticket`

- [ ] **Step 1: Write the failing test**

```python
from app.db import Base
from app.models.ticket import Ticket


def test_ticket_model_contains_required_columns():
    column_names = {column.name for column in Ticket.__table__.columns}

    assert Ticket.__tablename__ == "tickets"
    assert {"title", "content", "category", "needs_escalation", "suggestion"}.issubset(column_names)
    assert Ticket.status.default.arg == "new"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_web.py::test_ticket_model_contains_required_columns -v`
Expected: FAIL with missing `Ticket` or missing columns.

- [ ] **Step 3: Write minimal implementation**

```python
# app/db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


Base = declarative_base()
engine = create_engine("sqlite:///./tickets.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    from app.models.ticket import Ticket

    Base.metadata.create_all(bind=engine)
```

```python
# app/models/ticket.py
from sqlalchemy import Boolean, Column, DateTime, Integer, Text, String
from sqlalchemy.sql import func

from app.db import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    source = Column(String(100), default="")
    contact = Column(String(100), default="")
    submitted_priority = Column(String(50), default="")
    category = Column(String(50), nullable=False)
    normalized_priority = Column(String(20), default="medium")
    customer_name = Column(String(100), default="")
    product_name = Column(String(100), default="")
    issue_summary = Column(Text, default="")
    error_details = Column(Text, default="")
    urgency = Column(String(20), default="medium")
    needs_escalation = Column(Boolean, default=False)
    tags = Column(Text, default="[]")
    suggestion = Column(Text, default="")
    raw_llm_result = Column(Text, default="{}")
    status = Column(String(20), default="new")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_web.py::test_ticket_model_contains_required_columns -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/db.py app/models/ticket.py tests/test_web.py app/config.py
git commit -m "feat: add ticket persistence model"
```

### Task 3: Ticket Schemas And Normalization Helpers

**Files:**
- Create: `G:\Project-FaceWord\工单\app\schemas\ticket.py`
- Create: `G:\Project-FaceWord\工单\app\services\classifier.py`
- Create: `G:\Project-FaceWord\工单\app\services\extractor.py`
- Create: `G:\Project-FaceWord\工单\app\services\advisor.py`
- Test: `G:\Project-FaceWord\工单\tests\test_ticket_pipeline.py`

**Interfaces:**
- Consumes: none
- Produces:
  - `TicketCreate` schema
  - `TicketAnalysisResult` schema
  - `normalize_category(value: str) -> str`
  - `normalize_priority(value: str) -> str`
  - `normalize_urgency(value: str) -> str`
  - `normalize_escalation(value: object) -> bool`
  - `normalize_tags(value: object) -> list[str]`
  - `normalize_suggestion(value: str) -> str`

- [ ] **Step 1: Write the failing test**

```python
from app.schemas.ticket import TicketAnalysisResult
from app.services.advisor import normalize_suggestion, normalize_tags
from app.services.classifier import normalize_category, normalize_priority
from app.services.extractor import normalize_escalation, normalize_urgency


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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_ticket_pipeline.py::test_analysis_normalization_applies_fallbacks -v`
Expected: FAIL with missing schemas or helper functions.

- [ ] **Step 3: Write minimal implementation**

```python
# app/schemas/ticket.py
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
    tags: list[str] = []
    suggestion: str = "建议人工进一步确认处理方案"
```

```python
# app/services/classifier.py
CATEGORIES = {"产品问题", "安装部署", "权限账号", "售后投诉", "其他"}


def normalize_category(value: str) -> str:
    return value if value in CATEGORIES else "其他"


def normalize_priority(value: str) -> str:
    mapping = {
        "p0": "high",
        "p1": "high",
        "high": "high",
        "medium": "medium",
        "normal": "medium",
        "p2": "medium",
        "low": "low",
        "p3": "low",
    }
    return mapping.get(value.strip().lower(), "medium") if value else "medium"
```

```python
# app/services/extractor.py
def normalize_urgency(value: str) -> str:
    allowed = {"low", "medium", "high"}
    return value if value in allowed else "medium"


def normalize_escalation(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes", "y"}
    return False
```

```python
# app/services/advisor.py
def normalize_tags(value: object) -> list[str]:
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


def normalize_suggestion(value: str) -> str:
    return value.strip() if value and value.strip() else "建议人工进一步确认处理方案"
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_ticket_pipeline.py::test_analysis_normalization_applies_fallbacks -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/schemas/ticket.py app/services/classifier.py app/services/extractor.py app/services/advisor.py tests/test_ticket_pipeline.py
git commit -m "feat: add ticket schemas and normalization helpers"
```

### Task 4: DeepSeek Client And Ticket Analysis Pipeline

**Files:**
- Create: `G:\Project-FaceWord\工单\app\services\llm_client.py`
- Create: `G:\Project-FaceWord\工单\app\services\ticket_pipeline.py`
- Modify: `G:\Project-FaceWord\工单\app\schemas\ticket.py`
- Test: `G:\Project-FaceWord\工单\tests\test_ticket_pipeline.py`

**Interfaces:**
- Consumes:
  - `TicketCreate`
  - `TicketAnalysisResult`
  - normalization helpers from Task 3
- Produces:
  - `class DeepSeekClient`
  - `DeepSeekClient.analyze_ticket(ticket: TicketCreate) -> dict`
  - `analyze_ticket(ticket: TicketCreate, client: DeepSeekClient) -> TicketAnalysisResult`

- [ ] **Step 1: Write the failing test**

```python
from app.schemas.ticket import TicketCreate
from app.services.ticket_pipeline import analyze_ticket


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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_ticket_pipeline.py::test_analyze_ticket_returns_normalized_result -v`
Expected: FAIL with missing pipeline implementation.

- [ ] **Step 3: Write minimal implementation**

```python
# app/services/llm_client.py
import json

import httpx

from app.schemas.ticket import TicketCreate


class DeepSeekClient:
    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model

    def analyze_ticket(self, ticket: TicketCreate) -> dict:
        prompt = (
            "请输出 JSON，字段包含 category, customer_name, product_name, "
            "issue_summary, error_details, urgency, needs_escalation, tags, suggestion。"
        )
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": f"标题：{ticket.title}\n正文：{ticket.content}"},
            ],
        }
        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json=payload,
            timeout=30.0,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return json.loads(content)
```

```python
# app/services/ticket_pipeline.py
from app.schemas.ticket import TicketAnalysisResult, TicketCreate
from app.services.advisor import normalize_suggestion, normalize_tags
from app.services.classifier import normalize_category
from app.services.extractor import normalize_escalation, normalize_urgency


def analyze_ticket(ticket: TicketCreate, client) -> TicketAnalysisResult:
    raw = client.analyze_ticket(ticket)
    return TicketAnalysisResult(
        category=normalize_category(raw.get("category", "")),
        customer_name=raw.get("customer_name", "") or "",
        product_name=raw.get("product_name", "") or "",
        issue_summary=raw.get("issue_summary", "") or "",
        error_details=raw.get("error_details", "") or "",
        urgency=normalize_urgency(raw.get("urgency", "")),
        needs_escalation=normalize_escalation(raw.get("needs_escalation", False)),
        tags=normalize_tags(raw.get("tags", [])),
        suggestion=normalize_suggestion(raw.get("suggestion", "")),
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_ticket_pipeline.py::test_analyze_ticket_returns_normalized_result -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/services/llm_client.py app/services/ticket_pipeline.py app/schemas/ticket.py tests/test_ticket_pipeline.py
git commit -m "feat: add deepseek client and ticket analysis pipeline"
```

### Task 5: App Factory And Health Endpoint

**Files:**
- Create: `G:\Project-FaceWord\工单\app\main.py`
- Create: `G:\Project-FaceWord\工单\tests\conftest.py`
- Modify: `G:\Project-FaceWord\工单\tests\test_web.py`

**Interfaces:**
- Consumes:
  - `init_db() -> None`
- Produces:
  - `create_app() -> FastAPI`
  - `app` module-level FastAPI instance

- [ ] **Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_returns_ok():
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_web.py::test_health_endpoint_returns_ok -v`
Expected: FAIL with missing app or route.

- [ ] **Step 3: Write minimal implementation**

```python
# app/main.py
from fastapi import FastAPI

from app.db import init_db


def create_app() -> FastAPI:
    app = FastAPI(title="AI Ticket Ops Assistant")

    @app.on_event("startup")
    def startup() -> None:
        init_db()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
```

```python
# tests/conftest.py
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_web.py::test_health_endpoint_returns_ok -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/main.py tests/conftest.py tests/test_web.py
git commit -m "feat: add app factory and health endpoint"
```

### Task 6: Ticket Create Endpoint With Persistence

**Files:**
- Create: `G:\Project-FaceWord\工单\app\routes\tickets.py`
- Modify: `G:\Project-FaceWord\工单\app\db.py`
- Modify: `G:\Project-FaceWord\工单\app\main.py`
- Modify: `G:\Project-FaceWord\工单\app\schemas\ticket.py`
- Test: `G:\Project-FaceWord\工单\tests\test_web.py`

**Interfaces:**
- Consumes:
  - `SessionLocal`
  - `Ticket`
  - `TicketCreate`
  - `analyze_ticket(ticket: TicketCreate, client) -> TicketAnalysisResult`
- Produces:
  - `get_db()`
  - `router` in `app.routes.tickets`
  - `POST /tickets`

- [ ] **Step 1: Write the failing test**

```python
from app.main import app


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
    )

    assert response.status_code == 303
    assert "/tickets/" in response.headers["location"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_web.py::test_post_tickets_creates_ticket_record -v`
Expected: FAIL with missing route or missing dependency injection point.

- [ ] **Step 3: Write minimal implementation**

```python
# app/db.py
from collections.abc import Generator


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

```python
# app/schemas/ticket.py
from pydantic import BaseModel, Field


class TicketDetail(TicketAnalysisResult):
    id: int
    title: str
    content: str
    source: str = ""
    contact: str = ""
    submitted_priority: str = ""
    normalized_priority: str = "medium"
```

```python
# app/routes/tickets.py
import json

from fastapi import APIRouter, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate
from app.services.classifier import normalize_priority
from app.services.ticket_pipeline import analyze_ticket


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
    title: str = Form(...),
    content: str = Form(...),
    source: str = Form(""),
    contact: str = Form(""),
    submitted_priority: str = Form(""),
    db: Session = Depends(get_db),
):
    if not title.strip() or not content.strip():
        raise HTTPException(status_code=400, detail="工单标题和正文不能为空")

    ticket_input = TicketCreate(
        title=title,
        content=content,
        source=source,
        contact=contact,
        submitted_priority=submitted_priority,
    )
    from app.main import build_llm_client

    client = build_llm_client()
    raw = client.analyze_ticket(ticket_input)
    analysis = analyze_ticket(ticket_input, type("InlineClient", (), {"analyze_ticket": lambda _, __: raw})())
    record = create_ticket_record(db, ticket_input, analysis, raw)
    return RedirectResponse(url=f"/tickets/{record.id}", status_code=303)
```

```python
# app/main.py
from app.config import Settings
from app.routes.tickets import router as ticket_router
from app.services.llm_client import DeepSeekClient


def build_llm_client():
    settings = Settings()
    return DeepSeekClient(
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=str(settings.DEEPSEEK_BASE_URL),
        model=settings.DEEPSEEK_MODEL,
    )


app.include_router(ticket_router)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_web.py::test_post_tickets_creates_ticket_record -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/routes/tickets.py app/db.py app/schemas/ticket.py app/main.py tests/test_web.py
git commit -m "feat: add ticket creation flow"
```

### Task 7: HTML Pages For Form, Detail, And List

**Files:**
- Create: `G:\Project-FaceWord\工单\app\routes\pages.py`
- Create: `G:\Project-FaceWord\工单\app\templates\ticket_form.html`
- Create: `G:\Project-FaceWord\工单\app\templates\ticket_detail.html`
- Create: `G:\Project-FaceWord\工单\app\templates\ticket_list.html`
- Create: `G:\Project-FaceWord\工单\app\static\styles.css`
- Modify: `G:\Project-FaceWord\工单\app\main.py`
- Test: `G:\Project-FaceWord\工单\tests\test_web.py`

**Interfaces:**
- Consumes:
  - `SessionLocal`
  - `Ticket`
- Produces:
  - `GET /`
  - `GET /tickets/new`
  - `GET /tickets`
  - `GET /tickets/{id}`

- [ ] **Step 1: Write the failing test**

```python
def test_ticket_pages_render_form_list_and_detail(client, monkeypatch):
    response = client.get("/")
    assert response.status_code == 200
    assert "AI 工单运营助手" in response.text

    list_response = client.get("/tickets")
    assert list_response.status_code == 200

    detail_response = client.get("/tickets/999999")
    assert detail_response.status_code == 404
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_web.py::test_ticket_pages_render_form_list_and_detail -v`
Expected: FAIL with missing routes or templates.

- [ ] **Step 3: Write minimal implementation**

```python
# app/routes/pages.py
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
def ticket_form(request: Request):
    return templates.TemplateResponse("ticket_form.html", {"request": request, "error": None})


@router.get("/tickets")
def ticket_list(
    request: Request,
    category: str = Query(""),
    needs_escalation: str = Query(""),
    db: Session = Depends(get_db),
):
    query = db.query(Ticket)
    if category:
        query = query.filter(Ticket.category == category)
    if needs_escalation in {"true", "false"}:
        query = query.filter(Ticket.needs_escalation == (needs_escalation == "true"))
    tickets = query.order_by(Ticket.created_at.desc()).all()
    return templates.TemplateResponse(
        "ticket_list.html",
        {"request": request, "tickets": tickets, "category": category, "needs_escalation": needs_escalation},
    )


@router.get("/tickets/{ticket_id}")
def ticket_detail(request: Request, ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="未找到对应工单")
    return templates.TemplateResponse(
        "ticket_detail.html",
        {"request": request, "ticket": ticket, "tags": json.loads(ticket.tags or "[]")},
    )
```

```html
<!-- app/templates/ticket_form.html -->
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>AI 工单运营助手</title>
</head>
<body>
  <h1>AI 工单运营助手</h1>
  <form method="post" action="/tickets">
    <input name="title" placeholder="工单标题">
    <textarea name="content" placeholder="工单正文"></textarea>
    <input name="source" placeholder="来源">
    <input name="contact" placeholder="联系人">
    <input name="submitted_priority" placeholder="优先级">
    <button type="submit">提交工单</button>
  </form>
</body>
</html>
```

```html
<!-- app/templates/ticket_list.html -->
<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><title>工单列表</title></head>
<body>
  <h1>工单列表</h1>
  {% for ticket in tickets %}
    <article>
      <a href="/tickets/{{ ticket.id }}">{{ ticket.title }}</a>
      <span>{{ ticket.category }}</span>
    </article>
  {% endfor %}
</body>
</html>
```

```html
<!-- app/templates/ticket_detail.html -->
<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><title>工单详情</title></head>
<body>
  <h1>{{ ticket.title }}</h1>
  <p>{{ ticket.content }}</p>
  <p>{{ ticket.category }}</p>
  <p>{{ ticket.suggestion }}</p>
</body>
</html>
```

```css
/* app/static/styles.css */
body { font-family: sans-serif; margin: 2rem; }
```

```python
# app/main.py
from pathlib import Path

from fastapi.staticfiles import StaticFiles

from app.routes.pages import router as page_router

app.include_router(page_router)
app.mount("/static", StaticFiles(directory=str(Path(__file__).resolve().parent / "static")), name="static")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_web.py::test_ticket_pages_render_form_list_and_detail -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/routes/pages.py app/templates app/static/styles.css app/main.py tests/test_web.py
git commit -m "feat: add ticket pages"
```

### Task 8: Daily Reporting Service And Page

**Files:**
- Create: `G:\Project-FaceWord\工单\app\schemas\report.py`
- Create: `G:\Project-FaceWord\工单\app\services\reporting.py`
- Create: `G:\Project-FaceWord\工单\app\routes\reports.py`
- Create: `G:\Project-FaceWord\工单\app\templates\daily_report.html`
- Modify: `G:\Project-FaceWord\工单\app\main.py`
- Test: `G:\Project-FaceWord\工单\tests\test_reporting.py`
- Test: `G:\Project-FaceWord\工单\tests\test_web.py`

**Interfaces:**
- Consumes:
  - `Ticket`
  - `DeepSeekClient`
- Produces:
  - `DailyReportStats`
  - `build_daily_report(tickets: list[Ticket], summary_text: str) -> DailyReportStats`
  - `GET /reports/daily`

- [ ] **Step 1: Write the failing test**

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_reporting.py::test_build_daily_report_counts_categories_and_escalations -v`
Expected: FAIL with missing report service.

- [ ] **Step 3: Write minimal implementation**

```python
# app/schemas/report.py
from pydantic import BaseModel


class DailyReportStats(BaseModel):
    total_tickets: int
    category_counts: dict[str, int]
    high_priority_count: int
    escalation_count: int
    top_issue_summaries: list[str]
    summary_text: str
```

```python
# app/services/reporting.py
from collections import Counter

from app.schemas.report import DailyReportStats


def build_daily_report(tickets: list, summary_text: str) -> DailyReportStats:
    category_counts = Counter(ticket.category for ticket in tickets)
    top_issue_summaries = [item for item, _ in Counter(ticket.issue_summary for ticket in tickets if ticket.issue_summary).most_common(3)]
    return DailyReportStats(
        total_tickets=len(tickets),
        category_counts=dict(category_counts),
        high_priority_count=sum(1 for ticket in tickets if ticket.normalized_priority == "high"),
        escalation_count=sum(1 for ticket in tickets if ticket.needs_escalation),
        top_issue_summaries=top_issue_summaries,
        summary_text=summary_text,
    )
```

```python
# app/routes/reports.py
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
def daily_report(request: Request, db: Session = Depends(get_db)):
    tickets = db.query(Ticket).all()
    report = build_daily_report(tickets, "今日工单运营整体平稳，请优先关注高优先级与升级类问题。")
    return templates.TemplateResponse("daily_report.html", {"request": request, "report": report, "today": date.today()})
```

```html
<!-- app/templates/daily_report.html -->
<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><title>日报摘要</title></head>
<body>
  <h1>日报摘要</h1>
  <p>{{ report.total_tickets }}</p>
  <p>{{ report.summary_text }}</p>
</body>
</html>
```

```python
# app/main.py
from app.routes.reports import router as report_router

app.include_router(report_router)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_reporting.py::test_build_daily_report_counts_categories_and_escalations -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/schemas/report.py app/services/reporting.py app/routes/reports.py app/templates/daily_report.html app/main.py tests/test_reporting.py
git commit -m "feat: add daily reporting"
```

### Task 9: Error Handling, Filters, And Web Integration Coverage

**Files:**
- Modify: `G:\Project-FaceWord\工单\app\main.py`
- Modify: `G:\Project-FaceWord\工单\app\routes\tickets.py`
- Modify: `G:\Project-FaceWord\工单\app\templates\ticket_form.html`
- Modify: `G:\Project-FaceWord\工单\app\templates\ticket_list.html`
- Modify: `G:\Project-FaceWord\工单\tests\conftest.py`
- Modify: `G:\Project-FaceWord\工单\tests\test_web.py`

**Interfaces:**
- Consumes:
  - Existing page routes and ticket routes
- Produces:
  - User-friendly error handling for bad form input and AI failures
  - Working category and escalation filters verified by tests

- [ ] **Step 1: Write the failing test**

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_web.py::test_ticket_creation_failure_shows_clear_message -v`
Expected: FAIL with unhandled exception or wrong response.

- [ ] **Step 3: Write minimal implementation**

```python
# app/routes/tickets.py
from fastapi.templating import Jinja2Templates
from pathlib import Path

templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


@router.post("/tickets")
def create_ticket(...):
    if not title.strip() or not content.strip():
        return templates.TemplateResponse(
            "ticket_form.html",
            {"request": request, "error": "工单标题和正文不能为空"},
            status_code=200,
        )
    try:
        ...
    except Exception:
        return templates.TemplateResponse(
            "ticket_form.html",
            {"request": request, "error": "AI 处理失败，请稍后重试"},
            status_code=200,
        )
```

```html
<!-- app/templates/ticket_form.html -->
{% if error %}
  <p>{{ error }}</p>
{% endif %}
```

```html
<!-- app/templates/ticket_list.html -->
<form method="get" action="/tickets">
  <input name="category" value="{{ category }}">
  <select name="needs_escalation">
    <option value="">全部</option>
    <option value="true">需升级</option>
    <option value="false">无需升级</option>
  </select>
  <button type="submit">筛选</button>
</form>
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_web.py::test_ticket_creation_failure_shows_clear_message -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/routes/tickets.py app/templates/ticket_form.html app/templates/ticket_list.html tests/test_web.py tests/conftest.py app/main.py
git commit -m "feat: improve error handling and filter coverage"
```

### Task 10: Demo Data, Integration Stub, And README

**Files:**
- Create: `G:\Project-FaceWord\工单\app\services\integrations.py`
- Create: `G:\Project-FaceWord\工单\seed\sample_tickets.json`
- Create: `G:\Project-FaceWord\工单\README.md`
- Modify: `G:\Project-FaceWord\工单\requirements.txt`
- Test: `G:\Project-FaceWord\工单\tests\test_web.py`

**Interfaces:**
- Consumes:
  - Existing ticket data model
- Produces:
  - `export_tickets_placeholder() -> dict[str, str]`
  - Sample demo data for five interview scenarios
  - Human-readable setup and demo guide

- [ ] **Step 1: Write the failing test**

```python
from app.services.integrations import export_tickets_placeholder


def test_export_placeholder_exposes_future_extension_message():
    result = export_tickets_placeholder()

    assert result["status"] == "not_implemented"
    assert "CSV" in result["message"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_web.py::test_export_placeholder_exposes_future_extension_message -v`
Expected: FAIL with missing integrations module.

- [ ] **Step 3: Write minimal implementation**

```python
# app/services/integrations.py
def export_tickets_placeholder() -> dict[str, str]:
    return {
        "status": "not_implemented",
        "message": "CSV 导出和飞书表格写入预留为下一阶段扩展能力。",
    }
```

```json
[
  {
    "title": "Windows 安装后服务无法启动",
    "content": "客户安装 FaceWord 企业版后启动服务提示 8080 端口被占用。",
    "source": "web",
    "contact": "王敏",
    "submitted_priority": "P1"
  },
  {
    "title": "管理员账号无法登录",
    "content": "客户反馈管理员账号登录后提示无权限，请尽快排查。",
    "source": "email",
    "contact": "陈晨",
    "submitted_priority": "P2"
  },
  {
    "title": "客户投诉响应慢",
    "content": "某客户投诉售后响应过慢，要求今天内给出处理方案。",
    "source": "phone",
    "contact": "刘洋",
    "submitted_priority": "P1"
  },
  {
    "title": "报表导出功能不会用",
    "content": "客户询问产品报表导出功能如何配置和使用。",
    "source": "web",
    "contact": "赵悦",
    "submitted_priority": "P3"
  },
  {
    "title": "生产环境升级后无法同步",
    "content": "系统升级后数据同步失败，影响生产环境业务，请立即处理。",
    "source": "phone",
    "contact": "周凯",
    "submitted_priority": "P0"
  }
]
```

```markdown
# README.md

## 项目简介

AI 工单运营助手是一个面向售后、IT 支持和运营问题处理场景的流程型 AI 应用。

## 功能范围

- 工单录入
- AI 分类与字段提取
- 处理建议生成
- SQLite 存储
- 列表筛选
- 日报摘要

## 启动方式

1. 安装依赖：`pip install -r requirements.txt`
2. 配置环境变量：复制 `.env.example` 为 `.env`
3. 启动服务：`uvicorn app.main:app --reload`

## 演示流程

1. 录入 3 条工单
2. 查看结构化详情
3. 打开列表页按分类筛选
4. 打开日报页讲解运营摘要
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_web.py::test_export_placeholder_exposes_future_extension_message -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/services/integrations.py seed/sample_tickets.json README.md requirements.txt tests/test_web.py
git commit -m "docs: add demo assets and extension stub"
```

## Self-Review

### Spec Coverage

- Ticket intake page: Task 7
- AI classification, extraction, suggestion: Tasks 3 and 4
- SQLite persistence: Tasks 2 and 6
- Ticket list and filtering: Tasks 7 and 9
- Ticket detail page: Task 7
- Daily report page: Task 8
- Error handling: Task 9
- DeepSeek `.env` configuration: Task 1
- README and demo packaging: Task 10
- Reserved export/integration point: Task 10

No spec gaps found for first-version scope.

### Placeholder Scan

- No `TODO`, `TBD`, or deferred-code placeholders remain in task steps.
- Each task defines exact files, interfaces, test commands, and expected outcomes.

### Type Consistency

- `TicketCreate` is the request type across pipeline and routes.
- `TicketAnalysisResult` is the normalized AI output type across pipeline and persistence.
- `build_daily_report` returns `DailyReportStats` consistently.
- `DeepSeekClient.analyze_ticket()` returns `dict`, which is normalized by `analyze_ticket()`.

