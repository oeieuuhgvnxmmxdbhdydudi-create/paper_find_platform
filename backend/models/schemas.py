from pydantic import BaseModel
from typing import List, Optional


class Paper(BaseModel):
    id: str
    title: str
    authors: List[str] = []
    year: Optional[int] = None
    source: str
    url: Optional[str] = None
    pdf_url: Optional[str] = None
    abstract: Optional[str] = None
    venue: Optional[str] = None
    doi: Optional[str] = None
    is_oa: Optional[bool] = None
    citations: Optional[int] = None
    source_errors: Optional[List[str]] = []


class SearchResponse(BaseModel):
    query: str
    total_est: int
    results: List[Paper]
    next_from: Optional[int] = None
