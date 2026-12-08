from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.rag.ingestion.indexing import file_sha256, index_document
from apps.rag.models import IndexedDocument
from apps.rag.parsing import (
    DocumentParseError,
    NoExtractableTextError,
    extract_pdf_pages,
    pdf_chunks_from_pages,
    transcript_chunks,
)
from apps.resources.models import Resource
from apps.resources.permissions import is_resource_administrator


class Command(BaseCommand):
    help = "Extract and index ATL PDFs and available video transcripts for RAG."

    def add_arguments(self, parser):
        parser.add_argument(
            "--created-by",
            required=True,
            help="Email of an active employee or administrator account.",
        )
        parser.add_argument(
            "--pdf-dir",
            default=str(settings.BASE_DIR / "apps" / "resources" / "formats" / "pdf"),
            help="Directory containing PDF documents (recursively scanned).",
        )
        parser.add_argument(
            "--transcript-dir",
            default=str(
                settings.BASE_DIR
                / "apps"
                / "resources"
                / "formats"
                / "video"
                / "transcripts"
            ),
            help="Directory containing UTF-8 VTT, SRT, or TXT video transcripts.",
        )

    def handle(self, *args, **options):
        user_model = get_user_model()
        creator = user_model.objects.filter(
            email__iexact=options["created_by"],
        ).first()
        if creator is None or not is_resource_administrator(creator):
            raise CommandError(
                "--created-by must be an active employee or administrator account."
            )

        pdf_dir = Path(options["pdf_dir"])
        transcript_dir = Path(options["transcript_dir"])
        pdf_files = sorted(pdf_dir.rglob("*.pdf")) if pdf_dir.is_dir() else []
        transcript_files = (
            sorted(
                path
                for path in transcript_dir.rglob("*")
                if path.is_file() and path.suffix.lower() in {".vtt", ".srt", ".txt"}
            )
            if transcript_dir.is_dir()
            else []
        )
        if not pdf_files and not transcript_files:
            raise CommandError(
                "No PDF or video transcript files were found in the configured directories."
            )

        indexed = 0
        unchanged = 0
        skipped_scanned = 0
        errors = []

        for path in pdf_files:
            try:
                source_key = "pdf/{}".format(path.relative_to(pdf_dir).as_posix())
                digest = file_sha256(path)
                existing = IndexedDocument.objects.filter(
                    source_key=source_key,
                ).select_related("resource").first()
                if existing and existing.content_sha256 == digest:
                    unchanged += 1
                    self.stdout.write(
                        "{}: {} chunks (unchanged)".format(
                            path.name,
                            existing.chunks.count(),
                        )
                    )
                    continue

                pages = extract_pdf_pages(path)
                scanned_pages = sum(not text.strip() for _, text in pages)
                chunks = list(pdf_chunks_from_pages(pages))
                with transaction.atomic():
                    resource = self._get_pdf_resource(path, creator)
                    count, changed = index_document(
                        resource,
                        source_key,
                        path,
                        chunks,
                        content_sha256=digest,
                    )
                indexed += int(changed)
                unchanged += int(not changed)
                self.stdout.write(
                    "{}: {} chunks ({})".format(
                        path.name,
                        count if changed else resource.indexed_document.chunks.count(),
                        "indexed" if changed else "unchanged",
                    )
                )
                if scanned_pages:
                    self.stdout.write(
                        self.style.WARNING(
                            "{} image-only pages skipped; OCR is needed for those pages."
                            .format(scanned_pages)
                        )
                    )
            except NoExtractableTextError as error:
                skipped_scanned += 1
                self.stdout.write(
                    self.style.WARNING("{} skipped: {}".format(path.name, error))
                )
            except (DocumentParseError, OSError, ValueError) as error:
                errors.append("{}: {}".format(path.name, error))

        for path in transcript_files:
            try:
                source_key = "video-transcripts/{}".format(path.name)
                digest = file_sha256(path)
                existing = IndexedDocument.objects.filter(
                    source_key=source_key,
                ).select_related("resource").first()
                if existing and existing.content_sha256 == digest:
                    unchanged += 1
                    self.stdout.write(
                        "{}: {} chunks (unchanged)".format(
                            path.name,
                            existing.chunks.count(),
                        )
                    )
                    continue

                resource = self._video_resource_for_transcript(path)
                count, changed = index_document(
                    resource,
                    source_key,
                    path,
                    transcript_chunks(path),
                    content_sha256=digest,
                )
                indexed += int(changed)
                unchanged += int(not changed)
                self.stdout.write(
                    "{}: {} chunks ({})".format(
                        path.name,
                        count if changed else resource.indexed_document.chunks.count(),
                        "indexed" if changed else "unchanged",
                    )
                )
            except (DocumentParseError, OSError, ValueError) as error:
                errors.append("{}: {}".format(path.name, error))

        if errors:
            raise CommandError("Indexing errors:\n- {}".format("\n- ".join(errors)))

        video_count = Resource.objects.filter(
            resource_type=Resource.ResourceType.VIDEO,
            is_active=True,
        ).count()
        indexed_video_count = Resource.objects.filter(
            resource_type=Resource.ResourceType.VIDEO,
            is_active=True,
            indexed_document__isnull=False,
        ).count()
        if video_count and not indexed_video_count:
            self.stdout.write(
                self.style.WARNING(
                    "{} video links have no indexed transcript. Add a UTF-8 .vtt, "
                    ".srt, or .txt file named with its YouTube video ID under {}."
                    .format(video_count, transcript_dir)
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                "RAG indexing complete: {} sources indexed, {} unchanged, "
                "{} scanned PDFs skipped."
                .format(indexed, unchanged, skipped_scanned)
            )
        )

    @staticmethod
    def _get_pdf_resource(path, creator):
        title = path.stem.replace("_", " ").strip()
        if path.parent.name == "ATL Tinkering Curriculum":
            category = "ATL Syllabus"
        elif "introduction" in path.stem.casefold():
            category = "Introduction to ATL"
        else:
            category = "Notes & Resources"

        resource, _ = Resource.objects.get_or_create(
            title=title,
            resource_type=Resource.ResourceType.PDF,
            defaults={
                "description": "Local PDF indexed for retrieval-augmented search.",
                "language": Resource.Language.ENGLISH,
                "category": category,
                "created_by": creator,
            },
        )
        return resource

    @staticmethod
    def _video_resource_for_transcript(path):
        video_id = path.stem
        resources = Resource.objects.filter(
            resource_type=Resource.ResourceType.VIDEO,
            is_active=True,
        )
        matches = [
            resource
            for resource in resources
            if parse_qs(urlsplit(resource.original_source).query).get("v", [None])[0]
            == video_id
        ]
        if len(matches) != 1:
            raise ValueError(
                "Transcript filename must be the exact YouTube video ID for one "
                "active video resource."
            )
        return matches[0]
