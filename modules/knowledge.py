"""Curated financial-literacy knowledge with trusted-source validation."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "financial_education.json"
TRUSTED_SOURCE_DOMAINS = {
    "investor.sebi.gov.in",
    "sebi.gov.in",
    "amfiindia.com",
    "rbi.org.in",
    "nism.ac.in",
}


def is_trusted_source_url(url: str) -> bool:
    """Accept only HTTPS URLs hosted on a small allowlist of Indian finance sources."""
    try:
        parsed = urlparse(str(url or ""))
        host = (parsed.hostname or "").lower().rstrip(".")
        return parsed.scheme == "https" and any(
            host == domain or host.endswith("." + domain)
            for domain in TRUSTED_SOURCE_DOMAINS
        )
    except Exception:
        return False


def load_knowledge() -> list[dict[str, Any]]:
    with DATA_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("Knowledge base must be a list of articles.")
    # Invalid or non-approved links are excluded rather than displayed or sent to the model.
    return [
        article for article in data
        if isinstance(article, dict)
        and article.get("title")
        and article.get("content")
        and is_trusted_source_url(article.get("source_url", ""))
    ]


def _normalise_term(word: str) -> str:
    token = word.lower().strip(".,?!:;()[]{}\"'")
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 4 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def _tokenize(text: str) -> set[str]:
    import re

    stop_words = {
        "what", "when", "where", "which", "who", "why", "how", "does", "do", "did",
        "is", "are", "was", "were", "the", "a", "an", "to", "of", "in", "on", "for",
        "and", "or", "my", "me", "i", "you", "your", "it", "its", "with", "from",
        "about", "can", "could", "would", "should", "please", "explain", "tell", "show",
        "simple", "words", "example", "today", "yesterday", "won", "match", "football",
    }
    return {
        _normalise_term(word)
        for word in re.findall(r"[a-z0-9]+", str(text).lower())
        if len(word) > 2 and word.lower() not in stop_words
    }


def retrieve_knowledge(query: str, articles: list[dict[str, Any]] | None = None, top_k: int = 3) -> list[dict[str, Any]]:
    """Keyword retrieval over approved official/industry education references."""
    articles = articles if articles is not None else load_knowledge()
    articles = [
        article for article in articles
        if is_trusted_source_url(article.get("source_url", ""))
    ]
    terms = _tokenize(query)
    scored: list[tuple[int, dict[str, Any]]] = []
    for article in articles:
        title_terms = _tokenize(str(article.get("title", "")))
        keyword_terms = _tokenize(" ".join(article.get("keywords", [])))
        content_terms = _tokenize(str(article.get("content", "")))
        # Title matches carry the most weight; keywords are next, then body text.
        score = (
            3 * sum(1 for term in terms if term in title_terms)
            + 2 * sum(1 for term in terms if term in keyword_terms)
            + sum(1 for term in terms if term in content_terms)
        )
        if score:
            scored.append((score, article))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [article for _, article in scored[:top_k]]
