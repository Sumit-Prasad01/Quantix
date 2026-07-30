import os
import sys
from logging import exception

from src.config.config import settings
from src.utils.logger import logger
from src.vectorstore.azure_ai_search import AzureAISearchVectorStore


def search_vectorstore(query: str, top: int = 5):

    endpoint = settings.AZURE_SEARCH_ENDPOINT
    api_key = settings.AZURE_SEARCH_API_KEY
    index_name = settings.AZURE_SEARCH_INDEX_NAME

    if not endpoint or not api_key or not index_name:
        raise RuntimeError(
            "Missing Azure Search configuration. Set AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_API_KEY, and AZURE_SEARCH_INDEX_NAME in your .env."
        )

    store = AzureAISearchVectorStore(
        endpoint=endpoint, api_key=api_key, index_name=index_name
    )

    results = list(store.client.search(query, top=top))

    logger.info(f"Query : {query!r}")
    logger.info(f"Top : {top}")
    logger.info(f"Results : {len(results)}\n")

    for idx, result in enumerate(results, start=2):
        content = None
        try:
            content = result.get("content")

        except exception:
            content = getattr(results, "content", None)

        if content is None:
            try:
                content = result["content"]

            except Exception:
                content = str(result)

        snippet = (
            content.strip().replace("\n", " ")
            if isinstance(content, str)
            else "<no content>"
        )
        if len(snippet) > 350:
            snippet = snippet[:350].rstrip() + "..."

        logger.info(f"Result {idx}")
        logger.info(f"Content Snippet : {snippet}")
        logger.info(" " + "-" * 60)

    if not results:
        logger.info(
            "No results returned. Verify your index contents or try a different query."
        )

    return results


def main():

    if len(sys.argv) < 2:
        logger.info('Usage : python -m src.rag.retrival_debug "your query here"')
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    search_vectorstore(query)


if __name__ == "__main__":
    main()
