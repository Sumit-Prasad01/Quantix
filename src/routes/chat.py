from pydantic import BaseModel
from fastapi import APIRouter, HTTPException

from src.vectorstore.azure_ai_search import AzureAISearchVectorStore, Retriver
from src.llm.azure_openai import get_openai_client
from src.config.config import settings

router = APIRouter()

class ChatRequest(BaseModel):
    question : str
    company : str | None = None
    year : int | None = None


@router.post("/chat")
async def chat(request : ChatRequest):
    try:
        vector_store = AzureAISearchVectorStore(
            endpoint = settings.AZURE_SEARCH_ENDPOINT,
            api_key = settings.AZURE_SEARCH_API_KEY,
            index_name = settings.AZURE_SEARCH_INDEX_NAME
        )

        retriver = Retriver(vector_store.client)

        context = ""
        if request.company and request.year:
            docs = retriver.invoke(
                query = request.question,
                company = request.company,
                year = request.year
            )

        else:
            docs = retriver.invoke(
                query = request.question
            )

        context = "\n\n".join(doc.page_content for doc in docs)

        prompt = f"You are an expert financial analyst. Use the following context from corporate reports to answer the user's question. If the context does not contain relevant information, politely indicate that you do not have enough data.\n\nContext:\n{context}\n\nUser Question: {request.question}\n\nAnswer: "

        client = get_openai_client()
        response = client.chat.completions.create(
            model = settings.AZURE_OPENAI_CHAT_DEPLOYMENT,
            messages = [
                {
                    "role" : "user",
                    "content" : prompt
                 }
            ]
        )

        answer = response.choices[0].message.content

        return {
            "answer" : answer
        }

    except Exception as e:
        raise HTTPException(
            status_code = 500,
            detail = str(e)
        )