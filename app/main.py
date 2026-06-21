from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.db import init_db
from app.routes.pages import router as page_router
from app.routes.reports import router as report_router
from app.routes.tickets import router as ticket_router
from app.services.llm_client import DeepSeekClient


def build_llm_client() -> DeepSeekClient:
    return DeepSeekClient(get_settings())


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG, lifespan=lifespan)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(ticket_router)
    app.include_router(page_router)
    app.include_router(report_router)
    app.mount("/static", StaticFiles(directory=str(Path(__file__).resolve().parent / "static")), name="static")
    return app


app = create_app()
