import os
from types import SimpleNamespace

from pydantic import BaseModel, Field, field_validator

from src.config.config import settings
from src.database.save_metrics import save_metrics
from src.llm.azure_openai import get_structured_completions
from src.utils.logger import logger
from src.vectorstore.azure_ai_search import AzureAISearchVectorStore


class FinalcialMetrics(BaseModel):
    revenue: str | int | None = Field(None, alias="Revenue")
    net_income: str | int | None = Field(None, alias="Net Income")
    operating_income: str | int | None = Field(None, alias="Operating Income")
    cash_flow: str | int | None = Field(
        None, alias="Cash Flow from Operating Activities"
    )
    total_assets: str | int | None = Field(None, alias="Total Assets")
    total_liabilities: str | int | None = Field(None, alias="Total Liabilities")
    risk_factors: str | int | None = Field(None, alias="Top Risk Factors")
    growth_drivers: str | int | None = Field(None, alias="Top Growth Drivers")


class Retriver:
    def __init__(self, client):
        self.client = client

    def invoke(
        self, query: str, company: str | None, year: int | None = None, top_k: int = 20
    ) -> list:
        """
        Retrieve relevant chunks from Azure AI Search.
        """

        filter_expr = None

        if company and year:
            filter_expr = f"company eq '{company}'and year eq '{year}'"

        results = (
            self.client.search(search_text=query, top=top_k, filter=filter_expr)
            if filter_expr
            else self.client.search(search_text=query, top=top_k)
        )

        documents = []

        for result in results:
            content = result.get("content", "")
            documents.append(SimpleNamespace(page_content=content))

        return documents


def retrieve_context(retriver: Retriver, company: str, year: int) -> str:
    """
    Retrieve broad financial context from the vector store.
    """

    query = f"""
                Annual report financial statements,
                income statement,
                balance sheet,
                cash flow statement,
                risks,
                growth drivers,
                financial performance
                for {company} fical year {year}
            """

    documents = retriver.invoke(query=query, company=company, year=year, top_k=20)

    return "\n\n".join(doc.page_count for doc in documents)


def build_extraction_prompt(company: str, year: int, context: str) -> str:
    """
    Build KPI extraction prompt.
    """

    return f"""
                You are an expert financial analyst.
                Company : {company}
                Year : {year}

                Context :
                {context}

                Extract the following information:

                1. Revenue
                2. Net Income
                3. Operating Income
                4. Cash Flow from Operating Activities
                5. Total Assets
                6. Total Liabilities
                7. Top Risk Factors
                8. Top Growth Drivers

                Instructions:

                - Use only the provided context.
                - Return null if unavailable.
                - Financial values must match the report exactly.
                - Risk factors should be concise.
                - Growth drivers should be concise.
                - Return valid JSON only.
            """


def extract_financial_metrics(retriver: Retriver, company: str, year: int) -> dict:
    """
    Extract KPIs using RAG.
    """

    context = retrieve_context(retriver=retriver, company=company, year=year)

    prompt = build_extraction_prompt(company=company, year=year, context=context)

    metrics = get_structured_completions(prompt=prompt, response_model=FinalcialMetrics)

    return metrics.model_dump()


def main() -> None:

    company = "Apple"
    year = 2024

    vector_store = AzureAISearchVectorStore(
        endpoint=settings.AZURE_SEARCH_ENDPOINT,
        api_key=settings.AZURE_SEARCH_API_KEY,
        index_name=settings.AZURE_SEARCH_INDEX_NAME,
    )

    retriver = Retriver(vector_store.client)

    results = extract_financial_metrics(retriver=retriver, company=company, year=year)

    logger.info(f"\n Extracted KPIs for {company} {year}\n")

    for key, value in results.items():
        logger.info(f"{key}:")
        logger.info(value)
        logger.info("-" * 80)

    save_metrics(company=company, year=year, metrics=results)


if __name__ == "__main__":
    main()
