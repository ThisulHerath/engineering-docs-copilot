import json
from pathlib import Path

from app.ingestion import chunk_documents
from app.source_loaders import load_source


BACKEND_DIRECTORY = Path(__file__).resolve().parent
MANIFEST_FILE = BACKEND_DIRECTORY / "data" / "sources.json"


def main():
    sources = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    documents = []

    for source in sources:
        loaded_documents = load_source(source)
        documents.extend(loaded_documents)
        print(
            f"{source['source_id']}: "
            f"{len(loaded_documents)} document(s) or PDF page(s)"
        )

    chunks = chunk_documents(documents)

    print(f"\nTotal documents or PDF pages: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")

    for chunk in chunks[:3]:
        preview = " ".join(chunk.text.split())[:240]
        print(f"\n[{chunk.chunk_id}] {chunk.title}")
        print(f"Source: {chunk.source_url}")
        if chunk.page_number is not None:
            print(f"PDF page: {chunk.page_number}")
        print(f"Text: {preview}...")


if __name__ == "__main__":
    main()