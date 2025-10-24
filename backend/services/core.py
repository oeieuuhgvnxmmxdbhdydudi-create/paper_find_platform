from typing import List, Optional, Tuple
from models.schemas import Paper
from utils.http import fetch_json
import os

CORE_KEY = os.getenv('CORE_API_KEY')
CORE_API = 'https://api.core.ac.uk/v3/search/works'


async def search(
    q: str,
    limit: int = 10,
    year_gte: int = None,
    year_lte: int = None,
    oa_only: bool = False,
    offset: int = 0,
) -> Tuple[List[Paper], Optional[int]]:
    if not CORE_KEY:
        return [], None

    page = offset // max(limit, 1) + 1
    headers = {'Authorization': f'Bearer {CORE_KEY}'}
    params = {'q': q, 'pageSize': limit, 'page': page}

    try:
        response = await fetch_json(CORE_API, params=params, headers=headers)
        data = response.json() if hasattr(response, 'json') else {}
    except Exception:
        return [], None

    results: List[Paper] = []
    for item in (data.get('results') or [])[:limit]:
        title = item.get('title') or ''
        abstract = item.get('description') or ''
        authors = [a.get('name') for a in (item.get('authors') or []) if a.get('name')]

        year = None
        published = item.get('publishedDate')
        if published:
            try:
                year = int(str(published)[:4])
            except Exception:
                year = None

        doi = None
        for identifier in item.get('identifiers', []) or []:
            if identifier.get('type') == 'doi':
                doi = identifier.get('value')
                break

        pdf_url = item.get('bestFullTextUrl') or item.get('fullTextUrl')
        if oa_only and not pdf_url:
            continue

        results.append(
            Paper(
                id=f"CORE:{item.get('id')}",
                title=title,
                authors=authors,
                year=year,
                source='core',
                url=item.get('uri') or None,
                pdf_url=pdf_url,
                abstract=abstract,
                venue=item.get('sourceName'),
                doi=doi,
                is_oa=bool(pdf_url),
            )
        )

    next_offset = offset + limit if len(results) == limit else None
    return results, next_offset
