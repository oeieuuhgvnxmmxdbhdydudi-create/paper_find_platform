from typing import List
from models.schemas import Paper
from rapidfuzz import fuzz
import re


def normalize_title(t: str) -> str:
    t = t.lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def dedupe(papers: List[Paper]) -> List[Paper]:
    by_doi = {}
    results = []
    for p in papers:
        if p.doi:
            if p.doi in by_doi:
                # merge: prefer pdf_url
                existing = by_doi[p.doi]
                if not existing.pdf_url and p.pdf_url:
                    existing.pdf_url = p.pdf_url
                # extend authors if missing
                if not existing.authors and p.authors:
                    existing.authors = p.authors
            else:
                by_doi[p.doi] = p
                results.append(p)
    # handle those without doi
    no_doi = [p for p in papers if not p.doi]
    for p in no_doi:
        nt = normalize_title(p.title)
        found = False
        for ex in results:
            score = fuzz.ratio(normalize_title(ex.title), nt) / 100.0
            if score >= 0.92:
                found = True
                # merge fields
                if not ex.pdf_url and p.pdf_url:
                    ex.pdf_url = p.pdf_url
                if not ex.abstract and p.abstract:
                    ex.abstract = p.abstract
                break
        if not found:
            results.append(p)
    return results
