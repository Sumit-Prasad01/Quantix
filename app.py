import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.database.metrics import get_metrics
from src.database.postgres_sql import create_database
from src.database.create_table import create_tables
from src.vectorstore.create_index import create_index
from src.routes.ingestion