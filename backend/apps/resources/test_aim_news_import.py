from io import BytesIO, StringIO, TextIOWrapper
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase

from apps.resources.aim_news import AimNewsItem, parse_aim_news_html
from apps.resources.models import Resource, ResourceTag


class AimNewsParserTests(SimpleTestCase):
    def test_extracts_relevant_metadata_and_skips_unrelated_cards(self):
        markup = """
            <div class="card mb-4">
              <div class="card-body">
                <a href="https://news.example/atl"><img src="atl.png"></a>
                <h4 class="card-title"><strong>ATL schools event</strong></h4>
                <p>Published on August 12, 2025 by News Desk</p>
                <p>Students take part in an education event.</p>
              </div>
            </div>
            <div class="card mb-4">
              <div class="card-body">
                <a href="https://news.example/markets"><img src="fund.png"></a>
                <h4 class="card-title">Mutual fund market update</h4>
                <p>Published on August 12, 2025 by Finance Desk</p>
              </div>
            </div>
        """

        items = parse_aim_news_html(markup)

        self.assertEqual(
            items,
            [
                AimNewsItem(
                    title="ATL schools event",
                    source_url="https://news.example/atl",
                    published_on="August 12, 2025",
                    publisher="News Desk",
                    language="en",
                )
            ],
        )


class AimNewsImportCommandTests(TestCase):
    def setUp(self):
        self.employee = get_user_model().objects.create_user(
            email="news-manager@example.org",
            password="Resource-passphrase!47",
            first_name="News",
            last_name="Manager",
            account_type="employee",
        )
        self.item = AimNewsItem(
            title="ATL schools event",
            source_url="https://news.example/atl",
            published_on="August 12, 2025",
            publisher="News Desk",
            language="en",
        )

    @patch("apps.resources.management.commands.import_aim_news.fetch_aim_news")
    def test_dry_run_does_not_write_resources(self, fetch_news):
        fetch_news.return_value = [self.item._replace(title="ATL 🚀 schools event")]
        output = TextIOWrapper(BytesIO(), encoding="cp1252")

        call_command("import_aim_news", dry_run=True, stdout=output)

        output.flush()
        self.assertIn(
            "Matching AIM news entries: 1",
            output.buffer.getvalue().decode("cp1252"),
        )
        self.assertEqual(Resource.objects.count(), 0)

    @patch("apps.resources.management.commands.import_aim_news.fetch_aim_news")
    def test_import_is_idempotent(self, fetch_news):
        fetch_news.return_value = [self.item]

        call_command(
            "import_aim_news",
            created_by=self.employee.email,
            stdout=StringIO(),
        )
        call_command(
            "import_aim_news",
            created_by=self.employee.email,
            stdout=StringIO(),
        )

        self.assertEqual(Resource.objects.count(), 1)
        resource = Resource.objects.get()
        self.assertEqual(resource.category, "AIM News")
        self.assertEqual(resource.resource_type, "website_link")
        self.assertTrue(
            resource.tags.filter(name="Atal Innovation Mission").exists()
        )

    @patch("apps.resources.management.commands.import_aim_news.fetch_aim_news")
    def test_import_requires_an_employee_or_administrator(self, fetch_news):
        fetch_news.return_value = [self.item]
        with self.assertRaises(CommandError):
            call_command(
                "import_aim_news",
                created_by="missing@example.org",
                stdout=StringIO(),
            )
        self.assertEqual(Resource.objects.count(), 0)
