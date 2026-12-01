from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Document:
    document_id: str
    title: str
    source_path: str
    text: str
    source_url: str | None = None
    source_type: str = "markdown"
    fetched_at: str | None = None
    page_number: int | None = None


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    document_id: str
    title: str
    source_path: str
    chunk_index: int
    start_char: int
    end_char: int
    text: str
    source_url: str | None = None
    source_type: str = "markdown"
    fetched_at: str | None = None
    page_number: int | None = None


def load_markdown_documents(directory: str | Path) -> list[Document]:
    documents = []
    documents_path = Path(directory)

    for path in sorted(documents_path.rglob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue

        title = next(
            (
                line.removeprefix("# ").strip()
                for line in text.splitlines()
                if line.startswith("# ")
            ),
            path.stem,
        )

        documents.append(
            Document(
                document_id=path.stem,
                title=title,
                source_path=path.name,
                text=text,
            )
        )

    return documents


def chunk_documents(
    documents: list[Document],
    chunk_size: int = 600,
    overlap: int = 100,
) -> list[DocumentChunk]:
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks = []

    for document in documents:
        start_char = 0
        chunk_index = 0

        while start_char < len(document.text):
            end_char = min(start_char + chunk_size, len(document.text))

            if end_char < len(document.text):
                word_boundary = document.text.rfind(
                    " ",
                    start_char,
                    end_char,
                )
                if word_boundary > start_char:
                    end_char = word_boundary

            chunk_text = document.text[start_char:end_char].strip()

            if chunk_text:
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{document.document_id}:{chunk_index}",
                        document_id=document.document_id,
                        title=document.title,
                        source_path=document.source_path,
                        chunk_index=chunk_index,
                        start_char=start_char,
                        end_char=end_char,
                        text=chunk_text,
                        source_url=document.source_url,
                        source_type=document.source_type,
                        fetched_at=document.fetched_at,
                        page_number=document.page_number,
                    )
                )
                chunk_index += 1

            if end_char == len(document.text):
                break

            next_start = max(end_char - overlap, start_char + 1)
            next_word_boundary = document.text.find(
                " ",
                next_start,
                end_char,
            )
            if next_word_boundary != -1:
                next_start = next_word_boundary + 1

            start_char = next_start

    return chunks