# Brand Guardian AI

An agentic AI system that automatically audits YouTube videos for regulatory violations and brand compliance issues. It downloads videos, extracts transcripts and on-screen text, retrieves relevant compliance rules, and uses an LLM to generate a structured PASS/FAIL report with violation details.

---

## How It Works

The system runs a two-node LangGraph workflow:

```
YouTube URL → [Indexer Node] → [Auditor Node] → Compliance Report
```

1. **Indexer Node** — Downloads the YouTube video via `yt-dlp`, uploads it to Azure Video Indexer, and extracts the transcript and on-screen text (OCR).
2. **Auditor Node** — Retrieves relevant compliance rules from Azure AI Search (RAG), then sends the transcript + rules to Azure OpenAI to identify violations with severity levels and categories.

**Output:** A structured JSON report with a `PASS`/`FAIL` status, list of violations (severity, category, description), and a natural-language summary.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12+ |
| AI Orchestration | LangGraph, LangChain |
| LLM | Azure OpenAI |
| Video Processing | Azure Video Indexer, yt-dlp |
| RAG / Vector Search | Azure AI Search |
| Document Parsing | pypdf |
| API Server | FastAPI + Uvicorn |
| Frontend | Streamlit |
| Cloud Storage | Azure Storage Blob |
| Observability | Azure Monitor, OpenTelemetry |
| Auth | Azure Identity (MSAL) |

---

## Project Structure

```
Compliance_QA/
├── main.py                          # CLI entry point
├── requirements.txt
├── .env                             # API keys and config (not committed)
├── backend/
│   ├── scripts/
│   │   └── index_documents.py       # Indexes compliance PDFs into Azure Search
│   └── src/
│       ├── api/
│       │   ├── server.py            # FastAPI server with /audit endpoint
│       │   └── telemetry.py         # OpenTelemetry setup
│       ├── graph/
│       │   ├── workflow.py          # LangGraph workflow definition
│       │   ├── nodes.py             # Indexer and Auditor node logic
│       │   └── state.py             # Shared workflow state schema
│       └── services/
│           └── video_indexer.py     # Azure Video Indexer integration
└── docs/
    ├── influencer-guide-508.pdf     # Influencer marketing compliance rules
    └── youtube-ad-specs.pdf         # YouTube advertising specifications
```

---

## Setup

### Prerequisites

- Python 3.12+
- Azure subscription with: Video Indexer, OpenAI, AI Search, Storage Blob, Monitor
- PostgreSQL and Redis instances

### Installation

```bash
git clone https://github.com/your-username/Compliance_QA.git
cd Compliance_QA
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the root directory:

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_DEPLOYMENT=

# Azure Video Indexer
VIDEO_INDEXER_ACCOUNT_ID=
VIDEO_INDEXER_LOCATION=
VIDEO_INDEXER_SUBSCRIPTION_ID=
VIDEO_INDEXER_RESOURCE_GROUP=
VIDEO_INDEXER_ACCOUNT_NAME=

# Azure AI Search
AZURE_SEARCH_ENDPOINT=
AZURE_SEARCH_API_KEY=
AZURE_SEARCH_INDEX_NAME=

# Azure Storage
AZURE_STORAGE_CONNECTION_STRING=

# Azure Monitor
APPLICATIONINSIGHTS_CONNECTION_STRING=

```

### Index Compliance Documents

Before running audits, index the compliance PDFs into Azure AI Search:

```bash
python backend/scripts/index_documents.py
```

---

## Usage

### CLI

```bash
python main.py
```

### API Server

```bash
uvicorn backend.src.api.server:app --reload
```

Send an audit request:

```bash
curl -X POST http://localhost:8000/audit \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://youtu.be/your-video-id"}'
```

### Streamlit UI

```bash
streamlit run frontend/app.py
```

---

## Sample Output

```json
{
  "video_id": "vid_ce6c43bb",
  "final_status": "FAIL",
  "compliance_results": [
    {
      "severity": "CRITICAL",
      "category": "Misleading Claims",
      "description": "Absolute guarantee detected without substantiation"
    }
  ],
  "final_report": "Video contains 1 critical violation related to unsubstantiated claims. Immediate review required before publishing."
}
```

---

## Compliance Knowledge Base

The auditor references two regulatory documents:

- **Influencer Marketing Guide** — FTC disclosure requirements and influencer-specific rules
- **YouTube Ad Specs** — YouTube advertising policies and content specifications

---

## License

MIT
