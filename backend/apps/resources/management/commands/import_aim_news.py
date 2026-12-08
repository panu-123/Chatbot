from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.resources.aim_news import fetch_aim_news
from apps.resources.models import Resource, ResourceTag
from apps.resources.permissions import is_resource_administrator


class Command(BaseCommand):
    help = "Import ATL and education news links from the AIM news index."

    def add_arguments(self, parser):
        parser.add_argument(
            "--created-by",
            help="Email of an active employee or administrator account.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="List matching articles without changing the database.",
        )

    def handle(self, *args, **options):
        creator = None
        if not options["dry_run"]:
            email = options["created_by"]
            if not email:
                raise CommandError(
                    "Provide --created-by with an employee or administrator email."
                )
            user_model = get_user_model()
            creator = user_model.objects.filter(email__iexact=email).first()
            if creator is None or not is_resource_administrator(creator):
                raise CommandError(
                    "The --created-by account must be an active employee or administrator."
                )

        try:
            items = fetch_aim_news()
        except RuntimeError as error:
            raise CommandError(str(error)) from error

        if not items:
            raise CommandError(
                "No ATL or education news entries were found on the AIM index."
            )

        if options["dry_run"]:
            self.stdout.write("Matching AIM news entries: {}".format(len(items)))
            for item in items:
                line = "{} — {}".format(item.title, item.source_url)
                encoding = getattr(self.stdout, "encoding", None)
                if encoding:
                    line = line.encode(encoding, errors="replace").decode(encoding)
                self.stdout.write(line)
            return

        created = 0
        updated = 0
        with transaction.atomic():
            tag_names = ("AIM News", "Atal Innovation Mission", "Education")
            for item in items:
                description = (
                    "AIM news coverage related to ATL and education. Published on "
                    "{} by {}. Open the linked publisher page for the full report."
                ).format(item.published_on, item.publisher)
                defaults = {
                    "description": description,
                    "resource_type": Resource.ResourceType.WEBSITE_LINK,
                    "language": item.language,
                    "category": "AIM News",
                }
                resource = Resource.objects.filter(
                    title=item.title,
                    original_source=item.source_url,
                ).first()
                if resource is None:
                    resource = Resource.objects.create(
                        title=item.title,
                        original_source=item.source_url,
                        created_by=creator,
                        **defaults
                    )
                    created += 1
                else:
                    changed = False
                    for field, value in defaults.items():
                        if getattr(resource, field) != value:
                            setattr(resource, field, value)
                            changed = True
                    if changed:
                        resource.save()
                        updated += 1

                tags = [
                    ResourceTag.objects.get_or_create(name=name)[0]
                    for name in tag_names
                ]
                resource.tags.set(tags)

        self.stdout.write(
            self.style.SUCCESS(
                "AIM news import complete: {} created, {} updated.".format(
                    created,
                    updated,
                )
            )
        )
