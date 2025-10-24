import logging
import os
from collections import Counter
from typing import List

import httpx

logger = logging.getLogger(__name__)

STOPWORDS = {
    'the', 'and', 'is', 'in', 'to', 'of', 'we', 'a', 'an', 'for', 'on', 'by', 'this',
    'that', 'with', 'as', 'be', 'are', 'was', 'which', 'have', 'has'
}

HF_ENABLED = os.getenv('HF_SUMMARY_ENABLED', 'false').lower() == 'true'
HF_MODEL_URL = os.getenv('HF_SUMMARY_MODEL', 'https://api-inference.huggingface.co/models/facebook/bart-large-cnn')
HF_API_TOKEN = os.getenv('HF_API_TOKEN')
HF_TIMEOUT = float(os.getenv('HF_SUMMARY_TIMEOUT', '20'))


def sentence_tokenize(text: str) -> List[str]:
    import re

    sents = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sents if s.strip()]


def extract_keywords(text: str, top_k: int = 12) -> List[str]:
    import re

    words = re.findall(r"\w+", text.lower())
    words = [w for w in words if w not in STOPWORDS and len(w) > 2]
    freq = Counter(words)
    return [w for w, _ in freq.most_common(top_k)]


def extract_top_sentences(text: str, top_k: int = 6) -> List[str]:
    sentences = sentence_tokenize(text)
    if not sentences:
        return []
    import re

    words = re.findall(r"\w+", text.lower())
    freq = Counter(w for w in words if w not in STOPWORDS)
    scores = []
    for sentence in sentences:
        s_words = re.findall(r"\w+", sentence.lower())
        score = sum(freq.get(w, 0) for w in s_words)
        scores.append(score)
    ranked = sorted(range(len(sentences)), key=lambda idx: -scores[idx])[:top_k]
    ranked.sort()
    return [sentences[idx] for idx in ranked]


def partition_into_sections(text: str) -> dict:
    sentences = sentence_tokenize(text)
    sections = {'background': [], 'method': [], 'results': [], 'conclusion': []}
    method_tokens = {'method', 'approach', 'we propose', 'we present', 'using', 'based on'}
    result_tokens = {'result', 'show', 'demonstrate', 'we find', 'we show', 'achieve'}
    concl_tokens = {'conclude', 'conclusion', 'in conclusion', 'we conclude', 'therefore'}

    for sentence in sentences:
        lower = sentence.lower()
        if any(token in lower for token in concl_tokens):
            sections['conclusion'].append(sentence)
        elif any(token in lower for token in result_tokens):
            sections['results'].append(sentence)
        elif any(token in lower for token in method_tokens):
            sections['method'].append(sentence)
        else:
            sections['background'].append(sentence)

    for key in sections:
        if not sections[key] and sentences:
            sections[key].append(sentences[0])
    return sections


def _format_summary(text: str) -> dict:
    sections = partition_into_sections(text)
    bullets = extract_top_sentences(text, top_k=6)
    keywords = extract_keywords(text, top_k=12)
    return {
        'background': sections['background'][:2],
        'method': sections['method'][:2],
        'results': sections['results'][:2],
        'conclusion': sections['conclusion'][:2],
        'keywords': keywords,
        'bullets': bullets
    }


def _call_hf_summary(text: str) -> dict:
    if not HF_MODEL_URL:
        raise RuntimeError('HF_SUMMARY_MODEL is not configured')

    headers = {'Content-Type': 'application/json'}
    if HF_API_TOKEN:
        headers['Authorization'] = f'Bearer {HF_API_TOKEN}'

    payload = {
        'inputs': text[:4000],
        'parameters': {
            'max_length': 220,
            'min_length': 60,
            'do_sample': False
        }
    }

    with httpx.Client(timeout=HF_TIMEOUT) as client:
        response = client.post(HF_MODEL_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    summary_text = None
    if isinstance(data, list) and data:
        first = data[0]
        if isinstance(first, dict):
            summary_text = first.get('summary_text') or first.get('generated_text')
        elif isinstance(first, str):
            summary_text = first
    elif isinstance(data, dict):
        summary_text = data.get('summary_text') or data.get('generated_text')

    if not summary_text:
        raise RuntimeError(f'Unexpected response from Hugging Face summarizer: {data}')

    return _format_summary(summary_text.strip())


def _heuristic_summary(text: str) -> dict:
    return _format_summary(text)


def summarize(abstract: str) -> dict:
    if not abstract:
        return {
            'background': [],
            'method': [],
            'results': [],
            'conclusion': [],
            'keywords': [],
            'bullets': []
        }

    if HF_ENABLED:
        try:
            return _call_hf_summary(abstract)
        except Exception as exc:  # noqa: BLE001
            logger.warning('Falling back to heuristic summarizer: %s', exc)

    return _heuristic_summary(abstract)
