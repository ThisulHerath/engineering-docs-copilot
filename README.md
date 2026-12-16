# Lanka Gem Atlas

**A source-grounded knowledge copilot for Sri Lanka’s gems and jewellery sector.**

Lanka Gem Atlas helps people explore the industry and gives gem and jewellery exporters a starting point for researching official procedures. It retrieves passages from a curated document collection, reranks them, and asks an Azure OpenAI deployment to answer with citations.

> This is a learning and portfolio project. It is not an official government service and does not provide legal, regulatory, tax, or export advice. Always check the linked source and contact the responsible authority before acting on time-sensitive requirements.

## Contents

- [What it does](#what-it-does)
- [Architecture](#architecture)
- [RAG request flow](#rag-request-flow)
- [Current source collection](#current-source-collection)
- [Technology](#technology)
- [Run locally](#run-locally)
- [Configuration](#configuration)
- [API](#api)
- [Ingestion and evaluation](#ingestion-and-evaluation)
- [Project structure](#project-structure)
- [Current limitations](#current-limitations)
- [Roadmap](#roadmap)

## What it does

- Answers questions using retrieved passages from configured documents.
- Combines TF-IDF retrieval and local dense embeddings to find candidate passages.
- Uses a cross-encoder reranker to reorder the candidate passages.
- Sends the selected evidence to an Azure OpenAI deployment for a cited answer.
- Returns source titles, document URLs, page numbers when available, and retrieval scores.
- Provides a React interface with day and night themes and topic suggestions for learning and exporter research.

The **Learn the sector** and **Exporter desk** controls currently filter suggested questions. They do not change the backend prompt or retrieval settings.

## Architecture

~~~mermaid
flowchart LR
    subgraph Sources["Curated source collection"]
        EDB["Export Development Board<br/>PDF and HTML"]
        NGJA["National Gem and Jewellery Authority<br/>PDF and HTML"]
        CUSTOMS["Sri Lanka Customs<br/>HTML"]
    end

    subgraph Ingestion["Offline ingestion"]
        FETCH["Fetch HTML / PDF"]
        CLEAN["Extract text<br/>preserve HTML table rows"]
        CHUNK["Split into overlapping chunks"]
        JSON["processed_chunks.json"]
    end

    subgraph App["Application"]
        WEB["React + Vite UI"]
        API["FastAPI"]
        SPARSE["TF-IDF"]
        DENSE["FastEmbed embeddings"]
        RERANK["Cross-encoder reranker"]
        PROMPT["Grounded evidence prompt"]
        LLM["Azure OpenAI Responses API"]
    end

    EDB --> FETCH
    NGJA --> FETCH
    CUSTOMS --> FETCH
    FETCH --> CLEAN --> CHUNK --> JSON
    WEB -->|"POST /api/ask (development proxy)"| API
    API --> JSON
    JSON --> SPARSE
    JSON --> DENSE
    SPARSE --> RERANK
    DENSE --> RERANK
    RERANK --> PROMPT --> LLM
    LLM -->|"answer + source references"| API
    API --> WEB
~~~

## RAG request flow

~~~mermaid
sequenceDiagram
    actor User
    participant UI as React interface
    participant API as FastAPI /ask
    participant Search as Hybrid retriever
    participant Model as Azure OpenAI

    User->>UI: Ask a sector question
    UI->>API: JSON query and top_k
    API->>Search: Retrieve candidate chunks
    Search->>Search: TF-IDF + dense retrieval
    Search->>Search: Merge candidates and cross-encoder rerank
    Search-->>API: Top evidence chunks with metadata
    API->>Model: Question plus numbered evidence
    Model-->>API: Grounded answer with citation markers
    API-->>UI: Answer and source metadata
    UI-->>User: Answer with clickable source references
~~~

### Retrieval details

1. The TF-IDF retriever searches word and two-word features.
2. The FastEmbed retriever uses the <code>BAAI/bge-small-en-v1.5</code> embedding model.
3. The application combines up to 20 candidates from each retriever and removes duplicate chunk IDs.
4. The <code>Xenova/ms-marco-MiniLM-L-6-v2</code> cross-encoder scores the combined candidates.
5. The highest-ranked chunks are passed as numbered evidence to the language model.

The retrievers and reranker are initialized and cached in the API process. Their model files may need to download the first time they are initialized. The current implementation keeps the generated index and retrieval objects in local files and process memory; it does not use a hosted vector database.

## Current source collection

Sources are listed in <code>backend/data/sources.json</code>. The current manifest contains these institutional sources:

| Publisher | Material | Format |
| --- | --- | --- |
| Sri Lanka Export Development Board (EDB) | 2026 Diamonds, Gems & Jewellery industry capability report | PDF |
| National Gem and Jewellery Authority (NGJA) | AML/CFT/CPF guideline for gem and jewellery dealers | PDF |
| EDB | Gem export procedure | HTML |
| Sri Lanka Customs | Gem Unit information | HTML |
| NGJA | Gem dealer licence process | HTML |

The source manifest is the authoritative list for ingestion. Ingestion records the source URL and fetch time with the generated documents. PDF page numbers are carried into chunks when available.

Web pages can change without notice. In particular, licence and fee information should be checked against the live issuing-authority page. A successful fetch only confirms that a page was downloaded and parsed; review extracted text and chunks for quality before relying on them.

## Technology

- **Frontend:** React, Vite, JavaScript, CSS
- **API:** Python, FastAPI, Uvicorn
- **Sparse retrieval:** scikit-learn TF-IDF
- **Dense retrieval and reranking:** FastEmbed with ONNX Runtime
- **Generation:** OpenAI Python SDK connected to an Azure OpenAI / Microsoft Foundry deployment
- **Document ingestion:** Requests, Beautiful Soup, pypdf
- **Generated index:** JSON chunk file

## Run locally

### Prerequisites

The project has been developed in this workspace with Python 3.14, Node.js 24, and npm 11. Other compatible versions may work, but have not been documented here as verified.

You also need access to an Azure OpenAI deployment that supports the Responses API. Model availability, quota, and billing depend on your Azure resource and subscription.

### 1. Clone the repository

~~~powershell
git clone https://github.com/ThisulHerath/engineering-docs-copilot.git
cd engineering-docs-copilot
~~~

### 2. Create the Python environment and install packages

~~~powershell
py -m venv backend/.venv
.\backend\.venv\Scripts\python.exe -m pip install --upgrade pip
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
~~~

FastEmbed and the reranker may download model files when the retriever is first initialized. The first retrieval request can take longer while those files are downloaded and loaded.

### 3. Configure Azure OpenAI

Create <code>backend/.env</code> in your editor and set:

~~~dotenv
AZURE_OPENAI_BASE_URL=https://<your-resource>.services.ai.azure.com/openai/v1/
AZURE_OPENAI_API_KEY=<your-api-key>
AZURE_OPENAI_DEPLOYMENT=<your-deployment-name>
~~~

Use the endpoint and key shown for your own Azure resource, and the deployment name configured in Foundry. Keep this file private. Do not put credentials in React code, commit them, or paste them into issue reports.

### 4. Ingest the configured documents

Run from the repository root:

~~~powershell
.\backend\.venv\Scripts\python.exe backend/ingest_sources.py
~~~

This fetches the entries in <code>backend/data/sources.json</code>, extracts HTML and PDF text, chunks the documents, and writes <code>backend/data/processed_chunks.json</code>.

Review the printed previews and inspect important chunks—especially table content—before using a source for procedural or fee answers.

### 5. Start the API

In a new terminal, from the repository root:

~~~powershell
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend
~~~

The API and interactive docs are available at:

- Health: <http://127.0.0.1:8000/health>
- Swagger UI: <http://127.0.0.1:8000/docs>

### 6. Start the frontend

In another terminal:

~~~powershell
cd frontend
npm install
npm run dev
~~~

Open <http://localhost:5173>. During development, Vite forwards requests from <code>/api/...</code> to the FastAPI service at <code>http://127.0.0.1:8000</code> and removes the <code>/api</code> prefix.

After regenerating the chunk file, restart the API so its cached chunks and retriever are rebuilt.

## Configuration

| Variable | Purpose |
| --- | --- |
| <code>AZURE_OPENAI_BASE_URL</code> | Azure OpenAI v1 API base URL |
| <code>AZURE_OPENAI_API_KEY</code> | Secret key for the Azure resource |
| <code>AZURE_OPENAI_DEPLOYMENT</code> | Deployment name sent as the model identifier |

The backend reads these values from <code>backend/.env</code>. The repository ignores the backend environment file.

## API

FastAPI documents the live request and response schemas at <code>/docs</code>.

### <code>GET /health</code>

Returns a small health response:

~~~json
{
  "status": "ok"
}
~~~

### <code>GET /documents/chunks</code>

Returns document and chunk counts plus chunk metadata and text. This is useful for local inspection; avoid exposing full document text publicly without a reason.

### <code>GET /search?query=...&top_k=3</code>

Returns ranked chunks and retrieval scores without calling the language model. <code>top_k</code> is limited to 1–10.

### <code>POST /ask</code>

Request:

~~~json
{
  "query": "What are the stages in Sri Lanka's gem and jewellery value chain?",
  "top_k": 3
}
~~~

<code>query</code> must contain 1–2,000 characters. <code>top_k</code> defaults to 3 and is limited to 1–5.

The response contains the original query, a generated answer, and source objects with citation labels, chunk IDs, document titles, URLs, page numbers when available, scores, and retrieved evidence text. If retrieval returns no chunks, the API returns a document-grounded fallback answer with an empty source list.

Example PowerShell request:

~~~powershell
$payload = @{
    query = "What are the stages in Sri Lanka's gem and jewellery value chain?"
    top_k = 3
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/ask" -Method Post -ContentType "application/json" -Body $payload
~~~

## Ingestion and evaluation

The current retrieval evaluation set is in <code>backend/data/evaluation/retrieval_cases.json</code>. It contains **four labeled questions**, so its results are an early learning aid—not a reliable estimate of production accuracy.

Run the evaluation from the repository root:

~~~powershell
.\backend\.venv\Scripts\python.exe backend/evaluate_retrieval.py
~~~

The script reports relevant-result ranks, Hit@1, Hit@3, MRR@3, candidate hit rate, and reranked metrics. It compares TF-IDF, FastEmbed dense retrieval, and the combined reranked candidate set.

When chunking changes, chunk IDs can change. Update the relevant IDs in the evaluation file after reviewing the new chunks; otherwise the evaluation labels may refer to stale chunk IDs.

## Project structure

~~~text
engineering-docs-copilot/
├── backend/
│   ├── app/
│   │   ├── ingestion.py          # Document models, Markdown loading, chunking
│   │   ├── llm_client.py         # Azure OpenAI Responses API client
│   │   ├── main.py               # FastAPI endpoints
│   │   ├── retrieval.py          # TF-IDF, embeddings, hybrid reranking
│   │   └── source_loaders.py     # HTML and PDF extraction
│   ├── data/
│   │   ├── documents/            # Local Markdown documents
│   │   ├── evaluation/           # Labeled retrieval cases
│   │   ├── sources.json          # Configured external sources
│   │   └── processed_chunks.json # Generated ingestion output
│   ├── evaluate_retrieval.py
│   ├── ingest_sources.py
│   └── requirements.txt
└── frontend/
    ├── public/
    ├── src/
    │   ├── App.jsx
    │   ├── App.css
    │   └── index.css
    ├── index.html
    └── vite.config.js
~~~

## Current limitations

- The retrieval benchmark has four questions and needs broader coverage for both learning and exporter workflows.
- The audience selector changes suggested prompts only; answer style is currently shared.
- The current interface and evaluation examples are in English. Sinhala answer quality has not been evaluated.
- HTML and PDF extraction needs ongoing review. Tables and multi-column PDFs may not preserve their original layout perfectly.
- The model is instructed to answer from supplied evidence and cite it, but citation correctness still requires evaluation.
- There is no user authentication, request rate limiting, persistent vector database, or production monitoring configured.
- The Vite proxy is for local development. A hosted deployment needs an explicit frontend-to-API configuration and production security settings.

## Roadmap

- Expand and manually review a balanced evaluation set for exporters and learners, including questions the corpus cannot answer.
- Validate HTML and PDF extraction, table rows, page references, and source freshness.
- Make audience-specific response styles explicit in the API and UI.
- Evaluate answer faithfulness, citation correctness, retrieval quality, latency, and model usage.
- Add production deployment configuration, request controls, and monitoring before public release.

## Contributing and source use

Keep source URLs and document attribution with ingested content. Verify a source’s publisher and freshness before adding it to the manifest. Do not commit secrets or locally generated environment files.

Issues and pull requests are welcome for focused improvements to source quality, retrieval, evaluation, accessibility, and documentation.

