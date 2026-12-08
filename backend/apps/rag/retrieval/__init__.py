"""Future authorized retrieval of relevant indexed content."""
import math
import re
import unicodedata
from collections import Counter

from apps.rag.models import DocumentChunk


_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)
_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "can", "could", "did", "do", "does", "how", "in", "is", "it", "of",
    "on", "or", "should", "the", "to", "what", "when", "where", "which",
    "who", "why", "will", "with", "would",
}


def _normalize_token(token):
    if not token.isascii() or not token.isalpha():
        return token
    if len(token) > 5 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 5 and token.endswith("ing"):
        stem = token[:-3]
        return stem[:-1] if len(stem) > 2 and stem[-1] == stem[-2] else stem
    if len(token) > 4 and token.endswith("ed"):
        stem = token[:-2]
        return stem[:-1] if len(stem) > 2 and stem[-1] == stem[-2] else stem
    if len(token) > 4 and token.endswith(("ches", "shes", "sses", "xes", "zes")):
        return token[:-2]
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def tokenize(text):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    tokens = []
    for token in _TOKEN_RE.findall(normalized):
        if token in _STOPWORDS:
            continue
        token = _normalize_token(token)
        if (len(token) > 1 or token.isdigit()) and token not in _STOPWORDS:
            tokens.append(token)
    return tokens


def _bm25_scores(documents, query_terms):
    tokenized_documents = [tokenize(document.text) for document in documents]
    title_tokens = [
        tokenize(document.document.resource.title)
        for document in documents
    ]
    document_count = len(documents)
    if not document_count:
        return []

    lengths = [len(tokens) for tokens in tokenized_documents]
    average_length = sum(lengths) / document_count or 1
    document_frequency = Counter(
        term
        for tokens in tokenized_documents
        for term in set(tokens)
    )
    scores = []
    for document, tokens, title, length in zip(
        documents,
        tokenized_documents,
        title_tokens,
        lengths,
    ):
        frequencies = Counter(tokens)
        score = 0.0
        matched_terms = 0
        for term in query_terms:
            frequency = frequencies[term]
            in_title = term in title
            if frequency or in_title:
                matched_terms += 1
            if not frequency:
                if in_title:
                    inverse_frequency = math.log(
                        1
                        + (document_count - document_frequency[term] + 0.5)
                        / (document_frequency[term] + 0.5)
                    )
                    score += 2 * inverse_frequency
                continue
            inverse_frequency = math.log(
                1
                + (document_count - document_frequency[term] + 0.5)
                / (document_frequency[term] + 0.5)
            )
            denominator = frequency + 1.5 * (
                1 - 0.75 + 0.75 * length / average_length
            )
            score += inverse_frequency * frequency * 2.5 / denominator
            if in_title:
                score += 2 * inverse_frequency
        scores.append((score, matched_terms, document))
    return scores


def _excerpt(text, query_terms, max_chars=700):
    if len(text) <= max_chars:
        return text
    lowered = unicodedata.normalize("NFKC", text).casefold()
    positions = [lowered.find(term) for term in query_terms if lowered.find(term) >= 0]
    start = max(0, min(positions, default=0) - max_chars // 4)
    end = min(len(text), start + max_chars)
    if start:
        start = text.find(" ", start) + 1
    if end < len(text):
        end = text.rfind(" ", start, end)
    return text[start:end].strip()


def retrieve_passages(question, limit=5):
    query_terms = list(dict.fromkeys(tokenize(question)))
    if len(query_terms) < 2:
        return []

    chunks = list(
        DocumentChunk.objects.filter(document__resource__is_active=True)
        .select_related("document__resource")
    )
    ranked = _bm25_scores(chunks, query_terms)
    minimum_matches = max(2, math.ceil(len(query_terms) * 0.75))
    minimum_title_matches = min(
        len(query_terms),
        max(2, math.ceil(len(query_terms) * 0.6)),
    )
    ranked = sorted(ranked, key=lambda item: (-item[1], -item[0], item[2].pk))
    results = []
    seen_excerpts = set()
    for score, matched_terms, chunk in ranked:
        title_matches = len(
            set(query_terms).intersection(tokenize(chunk.document.resource.title))
        )
        if score <= 0 or (
            matched_terms < minimum_matches
            and title_matches < minimum_title_matches
        ):
            continue
        excerpt = _excerpt(chunk.text, query_terms)
        normalized_excerpt = " ".join(excerpt.casefold().split())
        if normalized_excerpt in seen_excerpts:
            continue
        seen_excerpts.add(normalized_excerpt)
        results.append(
            {
                "chunk": chunk,
                "score": score,
                "excerpt": excerpt,
            }
        )
        if len(results) >= limit:
            break
    return results
