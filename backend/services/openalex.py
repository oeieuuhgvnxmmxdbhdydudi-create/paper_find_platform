from typing import List, Optional, Tuple
from models.schemas import Paper
from utils.http import fetch_json
import urllib.parse


OPENALEX_API = 'https://api.openalex.org/works'


def _authors_from_item(item):
    authors = []
    for auth in item.get('authorships', []):
        name = auth.get('author', {}).get('display_name') or auth.get('author', {}).get('id')
        if name:
            authors.append(name)
    return authors


async def search(
    q: str,
    limit: int = 10,
    year_gte: int = None,
    year_lte: int = None,
    oa_only: bool = False,
    offset: int = 0,
) -> Tuple[List[Paper], Optional[int]]:
    page = offset // max(limit, 1) + 1
    params = {
        'search': q,
        'page': page,
        'per_page': limit,
        'select': 'id,display_name,authorships,publication_year,doi,primary_location,open_access,abstract_inverted_index'
    }
    url = OPENALEX_API + '?' + urllib.parse.urlencode(params)
    r = await fetch_json(url)
    data = r.json()

    results: List[Paper] = []
    for item in data.get('results', []):
        doi = item.get('doi')
        identifier = item.get('id')
        title = item.get('display_name') or ''
        year = item.get('publication_year')
        authors = _authors_from_item(item)

        abstract = None
        inverted = item.get('abstract_inverted_index')
        if isinstance(inverted, dict):
            words = sorted(inverted.items(), key=lambda pair: min(pair[1]))
            abstract = ' '.join(word for word, _ in words[:200])

        pdf_url = None
        primary_location = item.get('primary_location') or {}
        if primary_location.get('source') and primary_location.get('source', {}).get('open_access'):
            pdf_url = primary_location.get('source', {}).get('url')

        results.append(
            Paper(
                id=doi or identifier,
                title=title,
                authors=authors,
                year=year,
                source='openalex',
                url=identifier,
                pdf_url=pdf_url,
                abstract=abstract,
                doi=doi,
                is_oa=item.get('open_access', {}).get('is_oa') if item.get('open_access') else None,
            )
        )

    next_offset = offset + limit if len(results) == limit else None
    return results, next_offset
