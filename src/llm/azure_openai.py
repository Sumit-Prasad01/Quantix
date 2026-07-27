import json
import os
import re

import openai
from openai import AzureOpenAI
from pydantic import BaseModel

from src.config.config import settings
from src.utils.logger import logger


def get_openai_client() -> AzureOpenAI:
    """
    Create Azure OpenAI client.

    Returns:
        Azure OpenAI client.
    """

    return AzureOpenAI(
        api_key=settings.AZURE_SEARCH_API_KEY,
        api_version=settings.AZURE_OPENAI_API_VERSION,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
    )


def get_structured_completions(
    prompt: str, response_model: type[BaseModel], model: str | None = None
) -> BaseModel:
    """
    Generate structured output.

    Args:
        prompt: Input prompt.
        response_model: Pydantic response model.
        model: Azure OpenAI deployment name.

    Returns:
        Parsed response model.
    """

    model = model or settings.AZURE_OPENAI_CHAT_DEPLOYMENT

    client = get_openai_client()

    messages = [
        {"role": "system", "content": "You are an expert financial analyst."},
        {"role": "user", "content": prompt},
    ]

    try:
        response = client.beta.chat.completions.parse(
            model=model, messages=messages, response_format=response_model
        )

        try:
            parsed = response.choices[0].message.parsed
            logger.info("[debug] Structured parsed output: ", parsed)

        except Exception as e:
            logger.info(
                "[debug] Structured response received but could not access parsed field : ",
                e,
            )

        return response.choices[0].message.parsed

    except openai.BadRequestError as exc:
        msg = str(exc)
        if (
            "response_format" in msg
            or "json_schema" in msg
            or "Structured Outputs" in msg
        ):
            fallback = client.chat.completions.create(model=model, messages=messages)

            text = fallback.choices[0].message.content
            logger.info("[debug] Fallback raw text response:\n", text)

            match = re.search(r"\{.*\}", text, re.S)
            json_text = match.group(0) if match else text

            try:
                if isinstance(json_text, str) and json_text.strip() in (
                    "null",
                    "None",
                    "",
                ):
                    if hasattr(response_model, "model_construct"):
                        return response_model.model_construct()

                    try:
                        return (
                            response_model.model_validate({})
                            if hasattr(response_model, "model_validate")
                            else response_model.parse_obj({})
                        )

                    except Exception:
                        raise RuntimeError(
                            "Model returned null and cannot construct an empty instance; please check the model schema or use a deployment that supports structured outputs."
                        )

                if hasattr(response_model, "model_validate_json"):
                    parsed = response_model.model_validate_json(json_text)

                else:
                    parsed = response_model.parse_raw(json_text)

            except Exception as e:
                raise RuntimeError(
                    f"Failed to parse JSON fallback response: {e}\nRaw output:\n{text}"
                ) from e

        raise
