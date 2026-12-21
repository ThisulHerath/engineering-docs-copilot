import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from .ingestion import DocumentChunk

import json 
from typing import Any

from .retrieval import HybridRerankingRetriever
from .tools import search_knowledge_base

SEARCH_KNOWLEDGE_BASE_TOOL = {
    "type": "function",
    "name": "search_knowledge_base",
    "description": (
        "Search the Sri Lankan gems and jewellery knowledge base for "
        "relevant evidence. Use this for questions about the sector, "
        "gem exports, licences, regulations, or related topics."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "A focused search query for the knowledge base.",
            },
            "top_k": {
                "type": "integer",
                "description": "Number of evidence chunks to retrieve, from 1 to 8.",
                "minimum": 1,
                "maximum": 8,
            },
        },
        "required": ["query"],
        "additionalProperties": False,
    },
}


BACKEND_DIRECTORY = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIRECTORY / ".env")


@lru_cache(maxsize=1)
def get_llm_client() -> OpenAI:
    base_url = os.getenv("AZURE_OPENAI_BASE_URL")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")

    if not base_url:
        raise RuntimeError("AZURE_OPENAI_BASE_URL is missing from backend/.env")

    if not api_key:
        raise RuntimeError("AZURE_OPENAI_API_KEY is missing from backend/.env")

    return OpenAI(
        base_url=base_url,
        api_key=api_key,
    )

def execute_tool_call(
    tool_name: str,
    arguments_json: str,
    retriever: HybridRerankingRetriever,
) -> list[dict[str, Any]]:
    """Validate and execute one model-requested tool call."""

    if tool_name != "search_knowledge_base":
        raise ValueError(f"Unsupported tool: {tool_name}")

    try:
        arguments = json.loads(arguments_json)
    except json.JSONDecodeError as error:
        raise ValueError("The tool arguments were not valid JSON.") from error

    if not isinstance(arguments, dict):
        raise ValueError("The tool arguments must be a JSON object.")

    query = arguments.get("query")
    if not isinstance(query, str):
        raise ValueError("The tool query must be a string.")

    top_k = arguments.get("top_k", 5)
    if isinstance(top_k, bool) or not isinstance(top_k, int):
        raise ValueError("top_k must be an integer.")

    return search_knowledge_base(
        query=query,
        retriever=retriever,
        top_k=top_k,
    )

def generate_answer(
    question: str,
    chunks: list[DocumentChunk],
) -> str:
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT")

    if not deployment_name:
        raise RuntimeError(
            "AZURE_OPENAI_DEPLOYMENT is missing from backend/.env"
        )

    evidence_parts = []

    for citation_number, chunk in enumerate(chunks, start=1):
        location = chunk.title

        if chunk.page_number is not None:
            location += f", page {chunk.page_number}"

        evidence_parts.append(
            f"[{citation_number}] {location}\n{chunk.text}"
        )

    evidence = "\n\n".join(evidence_parts)

    response = get_llm_client().responses.create(
        model=deployment_name,
        instructions=(
            "Answer the user's question using only the supplied evidence. "
            "Cite evidence with its matching number, for example [1]. "
            "Never invent a citation. If the evidence does not answer the "
            "question, say that the available documents do not provide "
            "enough information. For legal or compliance topics, describe "
            "what the cited document says; do not present it as legal advice."
        ),
        input=(
            f"Question:\n{question}\n\n"
            f"Retrieved evidence:\n{evidence}"
        ),
        max_output_tokens=300,
        store=False,
    )

    answer = response.output_text.strip()

    if not answer:
        return "The model returned an empty answer."

    return answer