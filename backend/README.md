# Paper Finding Platform - Backend (MVP)

This is the backend skeleton for the Paper Finding Platform MVP.

Quick start

1. Create a virtual environment and activate it.
2. Copy `.env.example` to `.env` and set `CORE_API_KEY` if available.
3. pip install -r requirements.txt
4. Run: uvicorn app:app --reload --port 8000

Endpoints

- GET /api/health
- GET /api/search?q=... (stubbed)
- POST /api/download (302 proxy)
- POST /api/summarize (rule-based)
- GET /api/export/markdown?ids=1,2

Notes

- External source adapters are stubs; arXiv adapter has a minimal implementation.
- Summarization uses local rule-based extraction.
