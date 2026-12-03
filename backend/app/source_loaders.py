from datetime import datetime, timezone
from io import BytesIO

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

from .ingestion import Document


def load_source(source: dict) -> list[Document]:
    source_id = source["source_id"]
    source_title = source["title"]
    source_url = source["url"]
    source_type = source["type"].lower()

    response = requests.get(
        source_url,
        timeout=30,
        headers={"User-Agent": "EngineeringDocsCopilot/0.1"},
    )
    response.raise_for_status()

    fetched_at = datetime.now(timezone.utc).isoformat()

    if source_type == "html":
        return _load_html(
            response.text,
            source_id,
            source_title,
            source_url,
            fetched_at,
        )

    if source_type == "pdf":
        return _load_pdf(
            response.content,
            source_id,
            source_title,
            source_url,
            fetched_at,
        )

    raise ValueError(f"Unsupported source type: {source_type}")


def _load_html(
    html: str,
    source_id: str,
    source_title: str,
    source_url: str,
    fetched_at: str,
) -> list[Document]:
    soup = BeautifulSoup(html, "html.parser")

    for element in soup(
        ["script", "style", "nav", "footer", "header", "noscript", "form"]
    ):
        element.decompose()

    heading = soup.find("h1")
    title = heading.get_text(" ", strip=True) if heading else source_title

    content = soup.find("main") or soup.find("article") or soup.body or soup
    raw_lines = content.get_text(separator="\n").splitlines()

    boilerplate_markers = (
        "this application works best with",
        "the version that you are using is older than the supported version",
    )

    text_lines = []
    for line in raw_lines:
        cleaned_line = line.strip()
        if not cleaned_line:
            continue

        lowered_line = cleaned_line.casefold()
        if any(marker in lowered_line for marker in boilerplate_markers):
            continue

        text_lines.append(cleaned_line)

    text = "\n".join(text_lines)

    if heading:
        heading_text = heading.get_text(" ", strip=True)
        heading_position = text.find(heading_text)

        if heading_position >= 0:
            text = text[heading_position:]

    if not text:
        return []

    return [
        Document(
            document_id=source_id,
            title=title,
            source_path=f"{source_id}.html",
            text=text,
            source_url=source_url,
            source_type="html",
            fetched_at=fetched_at,
        )
    ]


def _load_pdf(
    pdf_bytes: bytes,
    source_id: str,
    source_title: str,
    source_url: str,
    fetched_at: str,
) -> list[Document]:
    reader = PdfReader(BytesIO(pdf_bytes))
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            continue

        documents.append(
            Document(
                document_id=f"{source_id}:page-{page_number:03d}",
                title=source_title,
                source_path=f"{source_id}.pdf",
                text=text,
                source_url=source_url,
                source_type="pdf",
                fetched_at=fetched_at,
                page_number=page_number,
            )
        )

    return documents