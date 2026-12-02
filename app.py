import os
import uvicorn

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.database.metrics import get_metrics
from src.database.postgres_sql import create_database
from src.database.create_table import create_tables
from src.vectorstore.create_index import create_index
from src.routes.ingestion import router as ingestion_router
from src.routes.chat import router as chat_router
from src.config.config import settings
from src.utils.logger import logger


app = FastAPI(
    title="Quantix - AI-Powered Investor Intelligence Platform"
)


@app.on_event("startup")
def startup_event():
    """
    Initialize database and vector index on app startup.
    """

    try:
        create_database()
        create_tables()
    except Exception as e:
        logger.warning(f"Warning: Could not initialize PostgreSQL: {e}")

    try:
        create_index(
            endpoint = settings.AZURE_SEARCH_ENDPOINT,
            api_key = settings.AZURE_SEARCH_API_KEY,
            index_name = settings.AZURE_SEARCH_INDEX_NAME
        )

    except Exception as e:
        logger.info(f"Warning: Could not create vector index: {e}")


app.include_router(
    ingestion_router,
    prefix = "/api",
    tags = ["Ingestion"]
)


app.include_router(
    chat_router,
    prefix = "/api",
    tags = ["Chat"]
)


app.mount(
    "/static",
    StaticFiles(directory = "static"),
    name = "static"
)

templates = Jinja2Templates(
    directory = "templates"
)


@app.get("/")
def dashboard(request : Request):
    """
    Render dashboard UI.
    """

    metrics = get_metrics()

    return templates.TemplateResponse(
        request = request,
        name = "dashboard.html",
        context = {
            "metrics" : metrics,
            "total_companies" : len(metrics),
            "total_reports" : len(metrics)
        }
    )


@app.get("/api/metrics")
def metrics():
    """
    Return KPI metrics.
    """

    return JSONResponse(
        content = get_metrics()
    )


@app.get("/health")
def health():
    return {
        "status" : "healthy"
    }


if __name__ == "__main__":

    uvicorn.run(
        app,
        host = "0.0.0.0",
        port = 8000
    )