from pathlib import Path

from langchain_core.documents import Document
from langchain_experimental.text_splitter import SemanticChunker
from langchain_openai import AzureOpenAIEmbeddings

from src.config.config import settings
from src.utils.logger import logger


def read_markdown(markdown_file: str) -> str:
    """
    Read markdown content.

        Args:
            markdown_file: Markdown file path.

        Returns:
            Markdown content.
    """

    return Path(markdown_file).read_text(encoding="utf-8")


def chunk_markdown(markdown_file: str, embeddings) -> list[Document]:
    """
    Generate semantic chunks from markdown.

    Args:
        markdown_file: Markdown file path.
        embeddings: Azure OpenAI embedding model.

    Returns:
        List of semantic chunks.
    """

    markdown_content = read_markdown(markdown_file)

    splitter = SemanticChunker(
        embeddings=embeddings, breakpoint_threshold_type="percentile"
    )

    return splitter.create_documents([markdown_content])


if __name__ == "__main__":
    endpoint = (settings.AZURE_OPENAI_ENDPOINT,)
    api_key = (settings.AZURE_SEARCH_API_KEY,)
    api_version = settings.AZURE_OPENAI_API_EMBEDDING_VERSION
    embedding_model = settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT

    if not endpoint or not api_key:
        raise RuntimeError(
            "Missing Azure OpenAI credentials. Set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY in .env."
        )

    embeddings = AzureOpenAIEmbeddings(
        model="text-embedding-ada-002",
        azure_endpoint=endpoint,
        api_key=api_key,
        api_version=api_version,
    )

    markdown_file = "data/markdown/2024_Apple.md"

    chunks = chunk_markdown(markdown_file=markdown_file, embeddings=embeddings)

    logger.info(f"Generated {len(chunks)} chunks\n")

    for index, chunk in enumerate(chunks[:3]):
        logger.info("=" * 80)
        logger.info(f"Chunk {index + 1}")
        logger.info("=" * 80)
        logger.info(chunk.page_content[:1000])
        logger.info("")
