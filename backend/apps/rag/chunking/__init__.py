"""Future page-aware text chunking utilities."""
import re


DEFAULT_CHUNK_SIZE = 1200
DEFAULT_CHUNK_OVERLAP = 180


def chunk_text(text, max_chars=DEFAULT_CHUNK_SIZE, overlap=DEFAULT_CHUNK_OVERLAP):
    if max_chars < 1:
        raise ValueError("max_chars must be positive.")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap must be non-negative and smaller than max_chars.")

    normalized = " ".join(text.split())
    if not normalized:
        return []

    words = normalized.split(" ")
    chunks = []
    start = 0
    while start < len(words):
        end = start
        length = 0
        while end < len(words):
            word_length = len(words[end])
            candidate_length = length + word_length + (1 if end > start else 0)
            if candidate_length > max_chars and end > start:
                break
            length = candidate_length
            end += 1

        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break

        next_start = end
        overlap_length = 0
        while (
            next_start > start
            and overlap_length + len(words[next_start - 1]) + 1 <= overlap
        ):
            next_start -= 1
            overlap_length += len(words[next_start]) + 1
        start = next_start if next_start > start else end

    return chunks
