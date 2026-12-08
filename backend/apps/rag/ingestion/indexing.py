import hashlib
from pathlib import Path

from django.db import transaction

from apps.rag.models import DocumentChunk, IndexedDocument


def file_sha256(path):
    digest_builder = hashlib.sha256()
    with Path(path).open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest_builder.update(block)
    return digest_builder.hexdigest()


def index_document(resource, source_key, path, chunks, content_sha256=None):
    digest = content_sha256 or file_sha256(path)
    existing = IndexedDocument.objects.filter(resource=resource).first()
    if existing is not None and existing.source_key != source_key:
        raise ValueError(
            "Resource is already indexed from a different source: {}".format(
                existing.source_key
            )
        )
    if IndexedDocument.objects.filter(source_key=source_key).exclude(
        resource=resource
    ).exists():
        raise ValueError("This source file is already indexed for another resource.")
    if existing is not None and existing.content_sha256 == digest:
        return 0, False

    chunks = list(chunks)
    if not chunks:
        raise ValueError("No searchable text was extracted from the source.")

    with transaction.atomic():
        document, _ = IndexedDocument.objects.update_or_create(
            resource=resource,
            defaults={
                "source_key": source_key,
                "content_sha256": digest,
            },
        )
        document.chunks.all().delete()
        DocumentChunk.objects.bulk_create(
            [
                DocumentChunk(
                    document=document,
                    chunk_index=index,
                    text=chunk["text"],
                    page_number=chunk.get("page_number"),
                    start_seconds=chunk.get("start_seconds"),
                )
                for index, chunk in enumerate(chunks)
            ],
            batch_size=500,
        )
    return len(chunks), True
