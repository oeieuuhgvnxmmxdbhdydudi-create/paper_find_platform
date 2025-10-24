from typing import List, Optional, Tuple
import os
from models.schemas import Paper
from utils.http import fetch_json

SS_SEARCH = 'https://api.semanticscholar.org/graph/v1/paper/search'


def _pick_first_location(item: dict):
    # Semantic Scholar paper object may contain 'openAccessPdf' with 'url'
    loc = item.get('openAccessPdf') or {}
    return loc.get('url')


async def search(
    q: str,
    limit: int = 10,
    year_gte: int = None,
    year_lte: int = None,
    oa_only: bool = False,
    offset: int = 0,
) -> Tuple[List[Paper], Optional[int]]:
    headers = {}
    key = os.getenv('SEMANTICSCHOLAR_API_KEY')
    if key:
        headers['x-api-key'] = key

    params = {
        'query': q,
        'limit': limit,
        'offset': offset,
        'fields': 'title,authors,year,abstract,url,openAccessPdf,venue,externalIds'
    }

    try:
        r = await fetch_json(SS_SEARCH, params=params, headers=headers)
        data = r.json() if hasattr(r, 'json') else {}
    except Exception:
        return [], None

    papers: List[Paper] = []
    if not isinstance(data, dict):
        return [], None

    items = data.get('data', []) or []
    for item in items:
        title = item.get('title') or ''
        abstract = item.get('abstract') or ''
        authors = [a.get('name') for a in item.get('authors', []) if a.get('name')]
        year = item.get('year')
        url = item.get('url')
        pdf_url = _pick_first_location(item)
        venue = item.get('venue')
        doi = None
        ext = item.get('externalIds') or {}
        if isinstance(ext, dict):
            doi = ext.get('DOI') or ext.get('doi')

        p = Paper(
            id=f"SS:{item.get('paperId')}",
            title=title,
            authors=authors,
            year=year,
            source='semanticscholar',
            url=url,
            pdf_url=pdf_url,
            abstract=abstract,
            venue=venue,
            doi=doi,
            is_oa=bool(pdf_url)
        )
        papers.append(p)

    next_offset = offset + limit if len(items) == limit else None
    return papers, next_offset
