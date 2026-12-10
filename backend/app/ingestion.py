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
        text = document.text
        start_char = 0
        chunk_index = 0
        minimum_tail_size = max(100, chunk_size // 4)

        while start_char < len(text):
            target_end = min(start_char + chunk_size, len(text))
            end_char = target_end

            if target_end < len(text):
                # Prefer a newline in the latter half of the chunk.
                line_boundary = text.rfind(
                    "\n",
                    start_char + chunk_size // 2,
                    target_end,
                )

                if line_boundary > start_char:
                    end_char = line_boundary
                else:
                    # If there is no suitable newline, use a word boundary.
                    word_boundary = text.rfind(
                        " ",
                        start_char + chunk_size // 2,
                        target_end,
                    )

                    if word_boundary > start_char:
                        end_char = word_boundary

            next_start = None

            if end_char < len(text):
                overlap_start = max(end_char - overlap, start_char + 1)

                # Resume at a line boundary when possible.
                next_line_boundary = text.find(
                    "\n",
                    overlap_start,
                    end_char,
                )

                if next_line_boundary >= 0:
                    next_start = next_line_boundary + 1
                else:
                    next_word_boundary = text.find(
                        " ",
                        overlap_start,
                        end_char,
                    )
                    next_start = (
                        next_word_boundary + 1
                        if next_word_boundary >= 0
                        else overlap_start
                    )

                # Include a very short remainder in this chunk.
                if len(text) - next_start < minimum_tail_size:
                    end_char = len(text)
                    next_start = None

            chunk_text = text[start_char:end_char].strip()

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

            if end_char == len(text):
                break

            start_char = next_start

    return chunks