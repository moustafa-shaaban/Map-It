# management/commands/populate_places.py

import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import connection
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from faker import Faker

from backend.places.models import Type, Place, Tag, Review
from backend.places.factories import TypeFactory, TagFactory, coordinates_on_land

User = get_user_model()
fake = Faker()


class Command(BaseCommand):
    help = "Ultra-fast population of places + reviews (integer ratings only)"

    def add_arguments(self, parser):
        parser.add_argument("--places", type=int, default=200)
        parser.add_argument("--categories", type=int, default=10)
        parser.add_argument("--tags", type=int, default=15)
        parser.add_argument("--reviews-per-place", type=float, default=3.0)
        parser.add_argument("--users", type=int, default=30)
        parser.add_argument("--batch-size", type=int, default=1000)
        parser.add_argument("--clear", action="store_true")
        parser.add_argument(
            "--country",
            type=str,
            default=None,
            help="Optional country code for coordinates (e.g. 'EG', 'US')",
        )

    def handle(self, *args, **options):
        places_count = options["places"]
        categories_count = options["categories"]
        tags_count = options["tags"]
        reviews_per_place = options["reviews_per_place"]
        users_count = options["users"]
        batch_size = options["batch_size"]
        clear = options["clear"]
        country = options["country"]

        # Temporary SQLite speed boosts
        is_sqlite = connection.vendor == "sqlite"
        if is_sqlite:
            with connection.cursor() as cursor:
                cursor.execute("PRAGMA journal_mode = MEMORY;")
                cursor.execute("PRAGMA synchronous = OFF;")
                cursor.execute("PRAGMA temp_store = MEMORY;")
                cursor.execute("PRAGMA cache_size = -128000;")
            self.stdout.write(self.style.WARNING("SQLite performance pragmas applied"))

        try:
            if clear:
                self.stdout.write(self.style.WARNING("Clearing existing data..."))
                Review.objects.all().delete()
                Place.objects.all().delete()
                Type.objects.all().delete()
                Tag.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("Cleared"))

            # 1. Types & Tags
            self.stdout.write("Creating types & tags...")
            types = TypeFactory.create_batch(categories_count)
            tags = TagFactory.create_batch(tags_count)
            self.stdout.write(self.style.SUCCESS(f"{len(types)} types, {len(tags)} tags"))

            # 2. Users
            self.stdout.write(f"Preparing {users_count} users...")
            users = []
            for i in range(users_count):
                user, _ = User.objects.get_or_create(
                    username=f"reviewer_{i+1}",
                    defaults={"email": f"reviewer_{i+1}@example.com"},
                )
                users.append(user)
            self.stdout.write(self.style.SUCCESS(f"{len(users)} users ready"))

            # 3. Generate + bulk create Places
            self.stdout.write(f"Generating {places_count} places...")
            place_objs = []
            for _ in range(places_count):
                name = fake.company() if random.random() > 0.4 else fake.street_name()
                lat, lon = coordinates_on_land(country)

                place_objs.append(
                    Place(
                        name=name,
                        description=fake.paragraph(nb_sentences=3),
                        type=random.choice(types),
                        phone=fake.phone_number(),
                        website=f"{slugify(name)[:40]}.com",
                        verified=random.random() > 0.25,
                        latitude=Decimal(str(lat)),
                        longitude=Decimal(str(lon)),
                    )
                )

            created_places = Place.objects.bulk_create(place_objs, batch_size=batch_size)
            self.stdout.write(self.style.SUCCESS(f"Created {len(created_places)} places"))

            # 4. Bulk Many-to-Many (Place ↔ Tag)
            self.stdout.write("Assigning tags...")
            ThroughModel = Place.tags.through
            m2m_objs = []
            for place in created_places:
                chosen = random.sample(tags, k=random.randint(2, min(4, len(tags))))
                for tag in chosen:
                    m2m_objs.append(ThroughModel(place_id=place.pk, tag_id=tag.pk))

            ThroughModel.objects.bulk_create(
                m2m_objs, batch_size=batch_size, ignore_conflicts=True
            )
            self.stdout.write(self.style.SUCCESS(f"Assigned {len(m2m_objs)} tag relations"))

            # 5. Reviews – strictly integer ratings
            self.stdout.write("Creating reviews (integer ratings only)...")
            review_objs = []
            created_count = 0

            for place in created_places:
                # Number of reviews can be float-based (average), that's fine
                n = max(0, int(random.gauss(reviews_per_place, 1.1)))

                for _ in range(n):
                    # === STRICT INTEGER RATING ===
                    rating = random.choices(
                        [1, 2, 3, 4, 5],
                        weights=[5, 10, 20, 35, 30]   # realistic distribution
                    )[0]
                    # rating is now guaranteed to be a pure Python int

                    review_objs.append(
                        Review(
                            place=place,
                            user=random.choice(users),
                            rating=rating,          # ← int only
                            comment=(
                                fake.paragraph(nb_sentences=random.randint(0, 2))
                                if random.random() < 0.65
                                else ""
                            ),
                        )
                    )

                    if len(review_objs) >= batch_size:
                        Review.objects.bulk_create(review_objs, batch_size=batch_size)
                        created_count += len(review_objs)
                        review_objs = []
                        self.stdout.write(f"  reviews: {created_count}")

            if review_objs:
                Review.objects.bulk_create(review_objs, batch_size=batch_size)
                created_count += len(review_objs)

            self.stdout.write(self.style.SUCCESS(f"Created {created_count} reviews"))

            # Final stats
            self.stdout.write("\n--- Final Statistics ---")
            self.stdout.write(f"Types     : {Type.objects.count()}")
            self.stdout.write(f"Tags      : {Tag.objects.count()}")
            self.stdout.write(f"Places    : {Place.objects.count()}")
            self.stdout.write(f"Reviews   : {Review.objects.count()}")
            self.stdout.write(f"Users     : {User.objects.count()}")

            # Quick verification that ratings are clean integers
            bad_ratings = Review.objects.exclude(rating__in=[1, 2, 3, 4, 5]).count()
            if bad_ratings:
                self.stdout.write(self.style.ERROR(f"WARNING: {bad_ratings} reviews have non-integer ratings!"))
            else:
                self.stdout.write(self.style.SUCCESS("All ratings are clean integers 1-5"))

        finally:
            if is_sqlite:
                with connection.cursor() as cursor:
                    cursor.execute("PRAGMA journal_mode = WAL;")
                    cursor.execute("PRAGMA synchronous = NORMAL;")
                self.stdout.write(self.style.WARNING("SQLite pragmas restored"))