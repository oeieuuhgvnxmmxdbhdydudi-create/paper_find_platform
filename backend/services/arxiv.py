import xml.etree.ElementTree as ET
from typing import List, Optional, Tuple
from models.schemas import Paper
from utils.http import fetch_text

ARXIV_API = 'https://export.arxiv.org/api/query'


def _safe_text(node):
    try:
        return node.text.strip() if node is not None and node.text else None
    except Exception:
        return None


async def search(
    q: str,
    limit: int = 10,
    year_gte: int = None,
    year_lte: int = None,
    oa_only: bool = False,
    offset: int = 0,
) -> Tuple[List[Paper], Optional[int]]:
    params = {
        'search_query': f'all:{q}',
        'start': offset,
        'max_results': limit
    }
    rtext = await fetch_text(ARXIV_API, params=params)
    # defensive: if empty response, return empty list
    if not rtext:
        return []

    # parse Atom XML
    try:
        root = ET.fromstring(rtext)
    except Exception:
        return []

    ns = {'atom': 'http://www.w3.org/2005/Atom'}
    results = []
    for entry in root.findall('atom:entry', ns):
        pid = _safe_text(entry.find('atom:id', ns)) or ''
        title = _safe_text(entry.find('atom:title', ns)) or ''
        summary = _safe_text(entry.find('atom:summary', ns)) or ''
        # authors
        authors = []
        for a in entry.findall('atom:author', ns):
            name = _safe_text(a.find('atom:name', ns))
            if name:
                authors.append(name)

        # published year
        year = None
        published = entry.find('atom:published', ns)
        if published is not None and published.text:
            try:
                year = int(published.text[:4])
            except Exception:
                year = None

        # DOI (if present inside arXiv metadata) - try common locations
        doi = None
        doi_node = entry.find('.//{http://arxiv.org/schemas/atom}doi')
        if doi_node is not None and doi_node.text:
            doi = doi_node.text.strip()

        # find PDF link (robust heuristics)
        pdf_url = None
        for link in entry.findall('atom:link', ns):
            href = link.attrib.get('href')
            if not href:
                continue
            title_attr = link.attrib.get('title', '').lower()
            type_attr = link.attrib.get('type', '').lower()
            rel_attr = link.attrib.get('rel', '').lower()
            if 'pdf' in title_attr or 'application/pdf' in type_attr or href.endswith('.pdf') or '/pdf/' in href:
                pdf_url = href
                break

        # fallback: sometimes the id URL can be converted to pdf by adding .pdf
        if not pdf_url and pid:
            if pid.endswith('/'):
                pid = pid[:-1]
            last = pid.split('/')[-1]
            if last:
                pdf_url = f'https://arxiv.org/pdf/{last}.pdf'

        if year_gte and year is not None and year < year_gte:
            continue
        if year_lte and year is not None and year > year_lte:
            continue

        paper = Paper(
            id=f"arXiv:{pid.split('/')[-1] if pid else ''}",
            title=title,
            authors=authors,
            year=year,
            source='arxiv',
            url=pid or None,
            pdf_url=pdf_url,
            abstract=summary,
            venue='arXiv',
            doi=doi,
            is_oa=True
        )
        results.append(paper)
    next_offset = offset + limit if len(results) == limit else None
    return results, next_offset
