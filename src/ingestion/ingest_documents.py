import os
from pathlib import Path

from langchain_openai import AzureOpenAIEmbeddings
from openai import vector_stores

from src.config.config import settings
from src.database.save_metrics import save_metrics
from src.ingestion.pdf_to_markdown import PdfToMarkdownConverter
from src.ingestion.semantic_chunker import chunk_markdown, markdown_file
from src.rag.kpi_extractor_rag import extract_financial_metrics
from src.utils.logger import logger
from src.vectorstore.azure_ai_search import AzureAISearchVectorStore, Retriver


def parse_company_year(pdf_file: Path) -> tuple[str, str]:
    """
    Parse company and year from a PDF filename.
    Supports names like `2024_Apple.pdf` and `2024_AnnualReport_Apple.pdf`.
    """

    stem = pdf_file.stem
    parts = stem.split("_")

    if parts and parts[0].isdigit():
        year = parts[0]
        company = parts[-1]

    elif len(parts) >= 2:
        company = parts[0]
        year = parts[1]

    else:
        company = stem
        year = ""

    return company, year


def ingest_documents(pdf_path: str, embeddings, vector_store) -> None:
    """
    Ingest a single PDF document.
    """

    pdf_file = Path(pdf_path)

    company, year = parse_company_year(pdf_file)
    logger.info(f"Ingesting {pdf_file.name} as company = {company!r}, year = {year!r}")

    converter = PdfToMarkdownConverter()

    markdown_file = converter.convert_pdf(pdf_path=pdf_path, output_dir="data/markdown")

    chunks = chunk_markdown(markdown_file=markdown_file, embeddings=embeddings)

    logger.info(f"Generated {len(chunks)} chunks for {pdf_file.name}")

    vector_store.upload_chunks(
        chunks=chunks,
        embeddings=embeddings,
        company=company,
        year=year,
        source_file=pdf_file.name,
    )

    metrics = extract_financial_metrics(
        retriver=Retriver(vector_store.client),
        company=company,
        year=int(year) if year.isdigit() else None,
    )

    if metrics:
        save_metrics(
            company=company,
            year=int(year) if str(year).isdigit() else None,
            metrics=metrics,
        )


def ingest_directory(input_dir: str) -> None:
    """
    Ingest all PDFs from a directory.
    """
    embeddings = AzureOpenAIEmbeddings(
        model=settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_key=settings.AZURE_OPENAI_API_KEY,
        api_version=settings.AZURE_OPENAI_API_VERSION,
    )

    vector_store = AzureAISearchVectorStore(
        endpoint=settings.AZURE_SEARCH_ENDPOINT,
        api_key=settings.AZURE_SEARCH_API_KEY,
        index_name=settings.AZURE_SEARCH_INDEX_NAME,
    )

    pdf_files = list(Path(input_dir).glob("*.pdf"))

    logger.info(f"Found {len(pdf_files)} PDFs")

    for pdf_file in pdf_files:
        ingest_documents(
            pdf_path=str(pdf_file), embeddings=embeddings, vector_store=vector_store
        )


if __name__ == "__main__":
    ingest_directory("data/raw_pdfs")
