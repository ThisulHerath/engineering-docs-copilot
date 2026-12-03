import json
from dataclasses import asdict
from pathlib import Path

import truststore

truststore.inject_into_ssl()

from app.ingestion import chunk_documents
from app.source_loaders import load_source


BACKEND_DIRECTORY = Path(__file__).resolve().parent
MANIFEST_FILE = BACKEND_DIRECTORY / "data" / "sources.json"
CHUNKS_FILE = BACKEND_DIRECTORY / "data" / "processed_chunks.json"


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

    CHUNKS_FILE.write_text(
        json.dumps(
            [asdict(chunk) for chunk in chunks],
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"\nTotal documents or PDF pages: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Saved chunks to: {CHUNKS_FILE}")

    shown_sources = set()

    for chunk in chunks:
        if chunk.source_path in shown_sources:
            continue

        shown_sources.add(chunk.source_path)
        preview = " ".join(chunk.text.split())[:240]

        print(f"\n[{chunk.chunk_id}] {chunk.title}")
        print(f"Source: {chunk.source_url}")

        if chunk.page_number is not None:
            print(f"PDF page: {chunk.page_number}")

        print(f"Text: {preview}...")


if __name__ == "__main__":
    main()