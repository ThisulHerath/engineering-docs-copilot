import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from .retrieval import HybridRerankingRetriever
from .tools import search_knowledge_base

import logging
from time import perf_counter

logger = logging.getLogger(__name__)

SEARCH_KNOWLEDGE_BASE_TOOL = {
    "type": "function",
    "name": "search_knowledge_base",
    "description": (
        "Search the Sri Lankan gems and jewellery knowledge base for "
        "evidence relevant to the user's question."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "A focused search query for the knowledge base.",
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
    top_k: int,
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

    started_at = perf_counter()

    results = search_knowledge_base(
        query=query,
        retriever=retriever,
        top_k=top_k,
    )

    elapsed_ms = (perf_counter() - started_at) * 1000

    logger.info(
        "tool_execution name=%s top_k=%d results=%d duration_ms=%.1f",
        tool_name,
        top_k,
        len(results),
        elapsed_ms,
    )

    return results


def generate_answer(
    question: str,
    retriever: HybridRerankingRetriever,
    top_k: int = 3,
) -> tuple[str, list[dict[str, Any]]]:
    """Ask the model to search the RAG corpus and answer from its evidence."""

    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT")

    if not deployment_name:
        raise RuntimeError(
            "AZURE_OPENAI_DEPLOYMENT is missing from backend/.env"
        )

    instructions = (
        "Answer the user's question using only evidence returned by the "
        "search_knowledge_base tool. Cite factual claims using the exact "
        "citation label provided with the evidence, for example [1]. "
        "Never invent a citation. If the evidence does not answer the "
        "question, say that the available documents do not provide enough "
        "information. For legal or compliance topics, describe what the "
        "cited document says; do not present it as legal advice."
    )

    # Keep the input items so we can continue the tool call with store=False.
    inputs: list[dict[str, Any]] = [
        {
            "role": "user",
            "content": question,
        }
    ]

    response = get_llm_client().responses.create(
        model=deployment_name,
        instructions=instructions,
        input=inputs,
        tools=[SEARCH_KNOWLEDGE_BASE_TOOL],
        tool_choice="required",
        max_output_tokens=300,
        store=False,
    )

    tool_calls = [
        item
        for item in response.output
        if item.type == "function_call"
    ]

    if not tool_calls:
        raise RuntimeError("The model did not request the knowledge-base tool.")

    sources: list[dict[str, Any]] = []
    tool_outputs: list[dict[str, str]] = []

    for tool_call in tool_calls:
        retrieved_evidence = execute_tool_call(
            tool_name=tool_call.name,
            arguments_json=tool_call.arguments,
            retriever=retriever,
            top_k=top_k,
        )

        evidence_for_this_call = []

        for evidence_item in retrieved_evidence:
            existing_source = next(
                (
                    source
                    for source in sources
                    if source["chunk_id"] == evidence_item["chunk_id"]
                ),
                None,
            )

            if existing_source is None:
                source = {
                    **evidence_item,
                    "citation": f"[{len(sources) + 1}]",
                }
                sources.append(source)
            else:
                source = existing_source

            evidence_for_this_call.append(source)

        tool_outputs.append(
            {
                "type": "function_call_output",
                "call_id": tool_call.call_id,
                "output": json.dumps(
                    evidence_for_this_call,
                    ensure_ascii=False,
                ),
            }
        )

    # Preserve the model's function-call item, then attach the Python result.
    inputs.extend(
        item.model_dump(exclude_none=True)
        for item in response.output
    )
    inputs.extend(tool_outputs)

    final_response = get_llm_client().responses.create(
        model=deployment_name,
        instructions=instructions,
        input=inputs,
        max_output_tokens=300,
        store=False,
    )

    answer = final_response.output_text.strip()

    if not answer:
        answer = "The model returned an empty answer."

    return answer, sources