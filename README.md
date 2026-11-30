# Chat with PDF

Upload a PDF and ask questions about it. The app splits the document into chunks, embeds them with Gemini, retrieves the most relevant chunks for each question, and answers using only that context, showing the sources and relevance scores.

Built as a hands-on project to learn Retrieval-Augmented Generation (RAG) from the ground up: the similarity search is written by hand in plain Python, with no vector-database or LLM framework hiding the mechanics.

[Demo](docs/demo.png)

## Features

- Upload a text-based PDF and index it in one click
- Semantic search over the document (meaning-based, not keyword-based)
- Answers grounded in the retrieved chunks, with sources and similarity scores shown
- Relevance threshold: vague or off-topic questions are refused instead of guessed
- Prompt instructs the model to say "I don't know" when the answer is not in the context
- Automatic retries with exponential backoff when the Gemini API returns 429 or 503
- Clean separation between API (FastAPI) and UI (Streamlit)

## Tech stack

| Part | Tool |
|---|---|
| Backend API | FastAPI, Pydantic, Uvicorn |
| UI | Streamlit |
| Embeddings | Gemini `gemini-embedding-001` |
| Answer generation | Gemini (default `gemini-2.5-flash-lite`, configurable) |
| PDF parsing | pypdf |
| HTTP client | httpx |

## How it works

```mermaid
flowchart LR
    subgraph Upload
        A[PDF] --> B[Extract text] --> C[Chunk text] --> D[Gemini embeddings] --> E[(In-memory store)]
    end
    subgraph Ask
        Q[Question] --> F[Embed question] --> G[Cosine similarity] --> H[Top 2 chunks] --> I[Prompt + Gemini] --> J[Answer + sources]
    end
    E -.-> G
```

1. **Upload:** the PDF text is extracted and split into 500-character chunks with a 50-character overlap, so sentences cut at a boundary are not lost.
2. **Embed:** each chunk is turned into a vector with Gemini's embedding model, in batches.
3. **Retrieve:** the question is embedded the same way and compared with every chunk using cosine similarity. The top 2 chunks are kept.
4. **Guard:** if the best score is below the threshold (`MIN_SCORE` in `backend/config.py`), the app asks for a more specific question instead of calling the model.
5. **Generate:** the chunks and the question go into a prompt that tells the model to answer only from the context. The answer is returned with its sources.

## Project structure

```
chat-with-pdf-rag/
├── backend/
│   ├── main.py            # FastAPI app, includes the routers
│   ├── config.py          # loads .env, model names, MIN_SCORE
│   ├── schemas.py         # Pydantic request/response models
│   ├── routes/
│   │   ├── ask.py         # POST /rag/ask
│   │   └── documents.py   # POST /rag/upload_pdf
│   ├── services/
│   │   ├── gemini.py      # API calls: embed, embed_many, generate (with retries)
│   │   ├── chunking.py    # text splitting
│   │   ├── pdf_reader.py  # PDF text extraction
│   │   └── rag.py         # add_document, search, answer
│   └── db/                # reserved for the pgvector step (not used yet)
├── frontend/
│   └── ui.py              # Streamlit app
├── requirements.txt
└── README.md
```

## Getting started

### Prerequisites

- Python 3.10 or newer (developed on 3.14)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/) (the free tier is enough)

### Setup

```bash
git clone https://github.com/Gopakuma/chat-with-pdf-rag.git
cd chat-with-pdf-rag

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your-key-here
GEMINI_MODEL=gemini-2.5-flash-lite
```

Never commit `.env`. It is already listed in `.gitignore`.

### Run

Start the API and the UI in two terminals, both from the project root with the virtual environment active:

```bash
# Terminal 1: API
uvicorn backend.main:app --reload --port 8000

# Terminal 2: UI
streamlit run frontend/ui.py
```

Open http://localhost:8501, upload a PDF in the sidebar, click **Process PDF**, then ask a question. Interactive API docs are at http://localhost:8000/docs.

### Configuration

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GEMINI_API_KEY` | yes | none | Gemini API key |
| `GEMINI_MODEL` | no | `gemini-2.5-flash-lite` | Model used to write answers |
| `RAG_API_URL` | no | `http://localhost:8000` | API address used by the Streamlit UI |

## API

### `POST /rag/upload_pdf`

Upload and index a PDF (`multipart/form-data`, field name `file`).

```bash
curl -X POST http://localhost:8000/rag/upload_pdf -F "file=@resume.pdf"
```
```json
{ "filename": "resume.pdf", "chunks": 5 }
```

### `POST /rag/ask`

Ask a question about the indexed documents.

```bash
curl -X POST http://localhost:8000/rag/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the education background?"}'
```
```json
{
  "answer": "...",
  "sources": [
    { "score": 0.702, "text": "..." },
    { "score": 0.693, "text": "..." }
  ]
}
```

## Design notes

- **Separate upload and ask endpoints.** Indexing is slow and happens once per document. Asking is fast and happens many times, so they are different operations.
- **Retrieval written by hand.** Cosine similarity and ranking are plain Python, to show exactly how semantic search works. Moving to a vector database only replaces that step.
- **Relevance threshold tuned on data.** Similarity scores are not probabilities. The cutoff was chosen by comparing scores for good questions and off-topic questions on a real document, and it is easy to re-tune in `config.py`.
- **Short questions with pronouns score lower.** A question like "what is his education" matches worse than one that names the subject, because the embedding has less to match on.
- **Retries with backoff.** Free-tier Gemini models can return 429 or 503 under load, so API calls retry with increasing delays.

## Limitations

- Chunks and vectors are stored **in memory**: restarting the API clears the index, and you need to upload the PDF again.
- One shared index for all uploads, with no per-document filtering.
- Text-based PDFs only. Scanned PDFs need OCR, which is not included.
- The free Gemini tier has rate limits, and Google may use free-tier inputs to improve its products. Do not upload confidential or third-party documents while using it.

## Roadmap

- [ ] Persistent storage with PostgreSQL + pgvector
- [ ] Per-document filtering of search results
- [ ] Streaming answers
- [ ] A small evaluation set to measure retrieval quality
- [ ] Docker Compose setup and deployment

## Author

**Gopakumar**, backend developer. [Portfolio](https://gopakuma.github.io/Portfolio2.1/)