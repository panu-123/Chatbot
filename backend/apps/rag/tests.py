from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from rest_framework.test import APITestCase

from apps.rag.chunking import chunk_text
from apps.rag.ingestion.indexing import index_document
from apps.rag.models import DocumentChunk, IndexedDocument
from apps.rag.parsing import extract_transcript_cues
from apps.rag.retrieval import tokenize
from apps.resources.models import Resource


class ChunkingTests(SimpleTestCase):
    def test_chunks_overlap_without_losing_source_words(self):
        chunks = chunk_text(
            "alpha beta gamma delta epsilon",
            max_chars=12,
            overlap=6,
        )

        self.assertEqual(
            chunks,
            ["alpha beta", "beta gamma", "gamma delta", "delta", "epsilon"],
        )
        self.assertEqual(" ".join(chunks).count("alpha"), 1)

    def test_tokenizer_matches_plural_english_terms(self):
        self.assertEqual(tokenize("sensors and displays"), ["sensor", "display"])


class TranscriptParsingTests(SimpleTestCase):
    def test_parses_vtt_cues_and_timestamps(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "video.vtt"
            path.write_text(
                "WEBVTT\n\n00:00:02.500 --> 00:00:04.000\n"
                "<v Teacher>Welcome to the ATL dashboard.</v>\n",
                encoding="utf-8",
            )

            cues = extract_transcript_cues(path)

        self.assertEqual(
            cues,
            [(2.5, "Welcome to the ATL dashboard.")],
        )


class IndexingTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="index-manager@example.org",
            password="Resource-passphrase!47",
            first_name="Index",
            last_name="Manager",
            account_type="employee",
        )
        self.resource = Resource.objects.create(
            title="ATL indexing fixture",
            resource_type=Resource.ResourceType.PDF,
            language=Resource.Language.ENGLISH,
            created_by=self.user,
        )

    def test_unchanged_sources_are_not_reindexed(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.pdf"
            path.write_text("indexed fixture text", encoding="utf-8")
            source_key = "pdf/fixture.pdf"
            chunk = {"text": "indexed fixture text", "page_number": 1}

            first_count, first_changed = index_document(
                self.resource,
                source_key,
                path,
                [chunk],
            )
            second_count, second_changed = index_document(
                self.resource,
                source_key,
                path,
                [],
            )

        self.assertEqual(first_count, 1)
        self.assertTrue(first_changed)
        self.assertEqual(second_count, 0)
        self.assertFalse(second_changed)
        self.assertEqual(DocumentChunk.objects.count(), 1)


class RagAskApiTests(APITestCase):
    def setUp(self):
        self.teacher = get_user_model().objects.create_user(
            email="teacher@example.org",
            password="Resource-passphrase!47",
            first_name="Asha",
            last_name="Patil",
            account_type="teacher",
        )
        self.client.force_authenticate(self.teacher)

    def add_indexed_resource(
        self,
        title,
        text,
        page_number=None,
        start_seconds=None,
        active=True,
        resource_type=Resource.ResourceType.PDF,
        original_source="",
    ):
        resource = Resource.objects.create(
            title=title,
            description="",
            resource_type=resource_type,
            language=Resource.Language.ENGLISH,
            category="ATL Syllabus",
            created_by=self.teacher,
            is_active=active,
            original_source=original_source,
        )
        document = IndexedDocument.objects.create(
            resource=resource,
            source_key="test/{}".format(title),
            content_sha256="a" * 64,
        )
        DocumentChunk.objects.create(
            document=document,
            chunk_index=0,
            text=text,
            page_number=page_number,
            start_seconds=start_seconds,
        )
        return resource

    def test_returns_relevant_passages_with_pdf_page_citations(self):
        self.add_indexed_resource(
            "ATL Arduino Guide",
            "Arduino boards connect sensors and control electronic projects.",
            page_number=8,
        )
        self.add_indexed_resource(
            "School Timetable",
            "The school timetable lists classroom periods and holidays.",
            page_number=2,
        )

        response = self.client.post(
            "/api/v1/chatbot/ask/",
            {"question": "How do Arduino boards control electronic projects?"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["passages"]), 1)
        passage = response.data["passages"][0]
        self.assertEqual(passage["resource"]["title"], "ATL Arduino Guide")
        self.assertEqual(passage["page_number"], 8)
        self.assertIn("Arduino boards", passage["excerpt"])

    def test_title_matching_prefers_the_requested_curriculum_level(self):
        self.add_indexed_resource(
            "Level 1",
            "This hands-on curriculum teaches basic electronics.",
            page_number=3,
        )
        self.add_indexed_resource(
            "General ATL Syllabus",
            "The curriculum covers many ATL topics and activities.",
            page_number=1,
        )

        response = self.client.post(
            "/api/v1/chatbot/ask/",
            {"question": "level 1 syllabus"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["passages"][0]["resource"]["title"],
            "Level 1",
        )

    def test_does_not_return_unrelated_results_for_one_word_questions(self):
        self.add_indexed_resource(
            "English ATL Handbook",
            "The handbook introduces the ATL program and its resources.",
        )

        response = self.client.post(
            "/api/v1/chatbot/ask/",
            {"question": "ATL"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["passages"], [])

    def test_requires_most_query_terms_to_match_before_returning_passages(self):
        self.add_indexed_resource(
            "School Handbook",
            "The school posts weekly updates for families.",
        )

        response = self.client.post(
            "/api/v1/chatbot/ask/",
            {"question": "How do I update the school timetable?"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["passages"], [])

    def test_returns_video_transcript_timestamp_and_link(self):
        self.add_indexed_resource(
            "ATL Dashboard Tutorial",
            "The dashboard displays ATL school information and compliance.",
            start_seconds=42.5,
            resource_type=Resource.ResourceType.VIDEO,
            original_source="https://www.youtube.com/watch?v=example",
        )

        response = self.client.post(
            "/api/v1/chatbot/ask/",
            {"question": "What does the dashboard display?"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        passage = response.data["passages"][0]
        self.assertEqual(passage["start_seconds"], 42.5)
        self.assertEqual(
            passage["resource"]["original_source"],
            "https://www.youtube.com/watch?v=example",
        )

    def test_does_not_retrieve_inactive_resource_chunks(self):
        self.add_indexed_resource(
            "Inactive Arduino Guide",
            "Arduino boards connect sensors.",
            page_number=3,
            active=False,
        )

        response = self.client.post(
            "/api/v1/chatbot/ask/",
            {"question": "Arduino sensors"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["passages"], [])

    def test_ask_endpoint_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            "/api/v1/chatbot/ask/",
            {"question": "Arduino sensors"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)
