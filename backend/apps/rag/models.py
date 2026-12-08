from django.db import models

from apps.resources.models import Resource


class IndexedDocument(models.Model):
    resource = models.OneToOneField(
        Resource,
        on_delete=models.CASCADE,
        related_name="indexed_document",
    )
    source_key = models.CharField(max_length=1024, unique=True)
    content_sha256 = models.CharField(max_length=64)
    indexed_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.resource.title


class DocumentChunk(models.Model):
    document = models.ForeignKey(
        IndexedDocument,
        on_delete=models.CASCADE,
        related_name="chunks",
    )
    chunk_index = models.PositiveIntegerField()
    text = models.TextField()
    page_number = models.PositiveIntegerField(null=True, blank=True)
    start_seconds = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ("document_id", "chunk_index")
        constraints = [
            models.UniqueConstraint(
                fields=("document", "chunk_index"),
                name="rag_document_chunk_uniq",
            )
        ]

    def __str__(self):
        return "{} chunk {}".format(self.document.resource.title, self.chunk_index)
