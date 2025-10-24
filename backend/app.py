from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
from models.schemas import Paper

load_dotenv()

app = FastAPI(title="Paper Finding Platform - Backend")

# CORS: allow frontend dev origins (can be configured via env CORS_ALLOWED_ORIGINS)
# default to common localhost origins used by Next.js dev server
_cors_origins = os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000')
try:
    _origins = [o.strip() for o in _cors_origins.split(',') if o.strip()]
except Exception:
    _origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get('/api/health')
async def health():
    return {"status": "ok", "ts": __import__('time').time()}


@app.get('/api/search')
async def search(q: str = Query(..., min_length=2, max_length=128),
                 from_: int = Query(0, alias='from'),
                 size: int = 20,
                 sources: Optional[str] = None,
                 year_gte: Optional[int] = None,
                 year_lte: Optional[int] = None,
                 oa_only: Optional[bool] = False):
    """Search across configured sources and return deduped results.

    This function concurrently calls adapters in services/ and merges results.
    """
    # determine which sources to call
    requested = {s.strip().lower() for s in (sources or '').split(',') if s.strip()} if sources else set()
    # available adapters
    adapters = {
        'arxiv': 'services.arxiv',
        'semanticscholar': 'services.semanticscholar',
        'openalex': 'services.openalex'
    }
    # optionally enable CORE if explicitly requested via env
    try:
        if os.getenv('ENABLE_CORE', 'false').lower() == 'true':
            adapters['core'] = 'services.core'
    except Exception:
        pass

    import asyncio
    import importlib
    from services.dedupe import dedupe

    # resolve which adapters to use
    resolved_adapters = {}
    for key, mod_path in adapters.items():
        if requested and key not in requested:
            continue
        try:
            module = importlib.import_module(mod_path)
            fn = getattr(module, 'search')
            resolved_adapters[key] = fn
        except Exception as exc:
            # late import error captured below when we try to call
            resolved_adapters[key] = exc  # sentinel for failure

    if not resolved_adapters:
        resolved_adapters = {key: importlib.import_module(path).search for key, path in adapters.items()}

    batch_limit = max(size, int(os.getenv('SEARCH_BATCH_LIMIT', '20')))

    source_states = {
        key: {
            'offset': 0,
            'exhausted': False,
        } for key in resolved_adapters.keys()
    }
    source_errors = {}
    all_candidates: List[Paper] = []
    deduped: List[Paper] = []

    async def fetch_source(key: str, state: dict):
        fn_or_exc = resolved_adapters[key]
        if isinstance(fn_or_exc, Exception):
            return key, [], None, str(fn_or_exc)
        fn = fn_or_exc
        try:
            papers, next_offset = await fn(
                q,
                limit=batch_limit,
                year_gte=year_gte,
                year_lte=year_lte,
                oa_only=oa_only,
                offset=state['offset'],
            )
            return key, papers, next_offset, None
        except Exception as exc:
            return key, [], None, str(exc)

    while True:
        target_count = from_ + size
        if target_count <= len(deduped):
            break

        active_sources = [key for key, state in source_states.items() if not state['exhausted']]
        if not active_sources:
            break

        fetch_tasks = [fetch_source(key, source_states[key]) for key in active_sources]
        gathered = await asyncio.gather(*[asyncio.create_task(task) for task in fetch_tasks])

        new_data = False
        for source_key, papers, next_offset, err in gathered:
            state = source_states.get(source_key)
            if state is None or state['exhausted']:
                continue
            if err:
                source_errors[source_key] = str(err)
                state['exhausted'] = True
                continue

            if next_offset is None or next_offset == state['offset']:
                state['exhausted'] = True
            else:
                state['offset'] = next_offset

            if not papers:
                continue

            for paper in papers:
                if not getattr(paper, 'source', None):
                    paper.source = source_key
                year_val = getattr(paper, 'year', None)
                if year_gte and year_val is not None and year_val < year_gte:
                    continue
                if year_lte and year_val is not None and year_val > year_lte:
                    continue
                if oa_only and not (getattr(paper, 'pdf_url', None) or '').strip():
                    continue
                all_candidates.append(paper)
                new_data = True

        if new_data:
            try:
                deduped = dedupe(all_candidates)
            except Exception:
                deduped = list(all_candidates)
        else:
            # no new data fetched in this iteration, terminate
            break

    if not deduped:
        deduped = []

    total_est = len(deduped)
    paged = deduped[from_: from_ + size]
    next_from = from_ + size if from_ + size < total_est else None

    resp = {
        "query": q,
        "total_est": total_est,
        "results": [p.dict() for p in paged],
        "next_from": next_from
    }
    if source_errors:
        resp['source_errors'] = source_errors
    return JSONResponse(resp)


class DownloadRequest(BaseModel):
    pdf_url: str
    title: Optional[str]


async def _download_impl(req: DownloadRequest):
    # Simple whitelist check for OA domains
    allowed = ["arxiv.org", "core.ac.uk", "zenodo.org", "doaj.org", "openreview.net"]
    from urllib.parse import urlparse
    parsed = urlparse(req.pdf_url)
    if parsed.hostname is None:
        raise HTTPException(status_code=400, detail="Invalid URL")
    if not any(h in parsed.hostname for h in allowed):
          raise HTTPException(status_code=403, detail="Domain not allowed for download")
    # Redirect to PDF URL (developer mode)
    return RedirectResponse(req.pdf_url)


@app.post('/api/download')
async def download(req: DownloadRequest):
    return await _download_impl(req)


@app.get('/api/download')
async def download_get(pdf_url: str = Query(...), title: Optional[str] = None):
    req = DownloadRequest(pdf_url=pdf_url, title=title)
    return await _download_impl(req)


class SummarizeRequest(BaseModel):
    title: Optional[str] = None
    abstract: Optional[str] = None
    pdf_url: Optional[str] = None


@app.post('/api/summarize')
async def summarize(req: SummarizeRequest):
    # Input validation: require abstract or pdf_url
    if not (req.abstract or req.pdf_url):
        raise HTTPException(status_code=400, detail="Provide either 'abstract' or 'pdf_url' for summarization")

    try:
        from services.summarize import summarize as svc_sum
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarizer not available: {e}")

    import asyncio
    TIMEOUT = float(os.getenv('SUMMARIZE_TIMEOUT', '2'))

    try:
        # If abstract is provided, summarize it. PDF summarization (pdf_url) is TODO.
        if req.abstract:
            summary = await asyncio.wait_for(asyncio.to_thread(svc_sum, req.abstract), timeout=TIMEOUT)
        else:
            # For now, if pdf_url provided but no abstract, we cannot fetch PDF in MVP
            # raise HTTPException(status_code=422, detail="PDF summarization not implemented in offline mode; provide abstract")
            
            # New implementation: fetch PDF content and extract text
            try:
                from utils.http import fetch_text
                import io
                from PyPDF2 import PdfReader
                
                # Fetch PDF content
                pdf_content = await fetch_text(req.pdf_url, timeout=TIMEOUT)
                
                # Parse PDF and extract text
                pdf_reader = PdfReader(io.BytesIO(pdf_content))
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                
                # Limit text length to prevent processing huge documents
                text = text[:10000]  # First 10k characters
                
                # Summarize extracted text
                summary = await asyncio.wait_for(asyncio.to_thread(svc_sum, text), timeout=TIMEOUT)
            except Exception as pdf_error:
                raise HTTPException(status_code=422, detail=f"Failed to process PDF: {str(pdf_error)}")
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Summarization timed out")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # normalize response shape
    resp = {
        'background': summary.get('background', []),
        'method': summary.get('method', []),
        'results': summary.get('results', []),
        'conclusion': summary.get('conclusion', []),
        'keywords': summary.get('keywords', []),
        'bullets': summary.get('bullets', [])
    }
    return JSONResponse(resp)


@app.get('/api/export/markdown')
async def export_markdown(ids: str = Query(...)):
    # Stub: return markdown text with IDs
    id_list = [i.strip() for i in ids.split(',') if i.strip()]
    md_lines = [f"# Export {len(id_list)} papers\n"]
    for pid in id_list:
        md_lines.append(f"- {pid}\n")
    return PlainTextResponse('\n'.join(md_lines), media_type='text/markdown')


@app.get('/api/export/bibtex')
async def export_bibtex(ids: str = Query(...)):
    """Export papers to BibTeX format"""
    id_list = [i.strip() for i in ids.split(',') if i.strip()]
    
    # For now, we'll generate a simple BibTeX entry for each ID
    # In a real implementation, you would look up the actual paper data
    bibtex_entries = []
    
    for i, pid in enumerate(id_list):
        # Simple BibTeX entry - in a real implementation you would fetch actual paper data
        entry = f"""@article{{paper{i+1},
  title={{{pid}}},
  author={{Unknown}},
  year={{Unknown}},
  journal={{Unknown}}
}}"""
        bibtex_entries.append(entry)
    
    return PlainTextResponse('\n\n'.join(bibtex_entries), media_type='text/plain')

