import os
from pathlib import Path

from langchain_openai import AzureOpenAIEmbeddings

from src.ingestion.pdf_to_markdown import PdfToMarkdownConverter
from src.ingestion.semantic_chunker import chunk_markdown
from src.vectorstore.azure_ai_search import AzureAISearchVectorStore
from src.rag.