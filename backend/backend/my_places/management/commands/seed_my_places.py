from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model

from backend.my_places.factories import UserFactory, CategoryFactory, PlaceFactory
from backend.my_places.models import Category, Place

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with realistic fake data for Categories and Places."

    def add_arguments(self, parser):
        parser.add_argument(
            "--users",
            type=int,
            default=10,
            help="Number of users to create (default: 10).",
        )
        parser.add_argument(
            "--categories-per-user",
            type=int,
            default=3,
            help="Number of categories per user (default: 3).",
        )
        parser.add_argument(
            "--places-per-category",
            type=int,
            default=5,
            help="Number of places per category (default: 5).",
        )
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Delete existing seeded data before seeding.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        n_users = options["users"]
        n_categories = options["categories_per_user"]
        n_places = options["places_per_category"]
        flush = options["flush"]

        if flush:
            self.stdout.write(self.style.WARNING("Flushing existing data..."))
            Place.objects.all().delete()
            Category.objects.all().delete()
            User.objects.filter(username__startswith="user_").delete()

        # ------------------------------------------------------------------
        # Users
        # ------------------------------------------------------------------
        self.stdout.write(f"Creating {n_users} users...")
        users = UserFactory.create_batch(n_users)

        total_categories = 0
        total_places = 0

        for user in users:
            # --------------------------------------------------------------
            # Categories (scoped to this user)
            # --------------------------------------------------------------
            categories = CategoryFactory.create_batch(
                n_categories, user=user
            )
            total_categories += len(categories)

            # --------------------------------------------------------------
            # Places (scoped to each category + user)
            # --------------------------------------------------------------
            for category in categories:
                PlaceFactory.create_batch(
                    n_places, category=category, user=user
                )
                total_places += n_places

        # In the command, right before the success message:
        from django.db import connection
        self.stdout.write(f"DB: {connection.settings_dict['NAME']}")
        self.stdout.write(f"Categories in DB now: {Category.objects.count()}")
        self.stdout.write(f"Places in DB now: {Place.objects.count()}")        

        self.stdout.write(
            self.style.SUCCESS(
                f"Done! Created {len(users)} users, "
                f"{total_categories} categories, "
                f"and {total_places} places."
            )
        )