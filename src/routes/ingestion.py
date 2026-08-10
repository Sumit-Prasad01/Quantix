import os
import shutil

from fastapi import APIRouter, File, UploadFile
from pathlib import Path

from langchain_openai import AzureOpenAIEmbeddings

from src.vectorstore.azure_ai_search import AzureAISearchVectorStore
from src.ingestion.ingest_documents import ingest_documents
from src.config.config import settings


router = APIRouter()


@router.post("/upload")
async def upload_documents(
    file : UploadFile = File(...)
):
    upload_dir = Path("data/raw_pdfs")
    upload_dir.mkdir(
        parents = True,
        exist_ok = True
    )

    file_path = upload_dir / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )

    embeddings = AzureOpenAIEmbeddings(
        model = settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
        azure_endpoint = settings.AZURE_OPENAI_ENDPOINT,
        api_key = settings.AZURE_OPENAI_API_KEY,
        api_version = settings.AZURE_OPENAI_API_VERSION
    )

    vector_store = AzureAISearchVectorStore(
        endpoint = settings.AZURE_SEARCH_ENDPOINT,
        api_key = settings.AZURE_SEARCH_API_KEY,
        index_name = settings.AZURE_SEARCH_INDEX_NAME
    )

    ingest_documents(
        pdf_path = str(file_path),
        embeddings = embeddings,
        vector_store = vector_store
    )


    return {
        "message" : "Document uploaded successfully.",
        "file_name" : file.filename
    }