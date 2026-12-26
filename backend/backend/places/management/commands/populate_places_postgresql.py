# management/commands/populate_places.py

import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import connection, transaction
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from faker import Faker

from backend.places.models import Type, Place, Tag, Review
from backend.places.factories import TypeFactory, TagFactory, coordinates_on_land

User = get_user_model()
fake = Faker()


class Command(BaseCommand):
    help = "Ultra-fast population of places + reviews (PostgreSQL optimized, integer ratings only)"

    def add_arguments(self, parser):
        parser.add_argument("--places", type=int, default=500)
        parser.add_argument("--categories", type=int, default=10)
        parser.add_argument("--tags", type=int, default=15)
        parser.add_argument("--reviews-per-place", type=float, default=3.5)
        parser.add_argument("--users", type=int, default=40)
        parser.add_argument("--batch-size", type=int, default=2000)
        parser.add_argument("--clear", action="store_true")
        parser.add_argument(
            "--country",
            type=str,
            default=None,
            help="Optional country code for more realistic coordinates (e.g. 'EG', 'US', 'DE')",
        )
        parser.add_argument(
            "--disable-indexes",
            action="store_true",
            help="Temporarily drop indexes on Place for maximum insert speed (recommended for >5k places)",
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
        disable_indexes = options["disable_indexes"]

        is_postgres = connection.vendor == "postgresql"

        if not is_postgres:
            self.stdout.write(self.style.WARNING(
                "This command is optimized for PostgreSQL. "
                "It will still work on other databases but slower."
            ))

        # ------------------------------------------------------------------
        # Optional: temporarily drop indexes for extreme speed
        # ------------------------------------------------------------------
        dropped_indexes = []
        if is_postgres and disable_indexes:
            self.stdout.write(self.style.WARNING("Temporarily dropping indexes on Place..."))
            with connection.cursor() as cursor:
                # Drop the indexes defined in Place.Meta.indexes
                cursor.execute("""
                    SELECT indexname FROM pg_indexes 
                    WHERE tablename = 'places_place' 
                    AND indexname NOT LIKE '%_pkey';
                """)
                for row in cursor.fetchall():
                    idx_name = row[0]
                    cursor.execute(f'DROP INDEX IF EXISTS "{idx_name}";')
                    dropped_indexes.append(idx_name)
            self.stdout.write(self.style.SUCCESS(f"Dropped {len(dropped_indexes)} indexes"))

        try:
            if clear:
                self.stdout.write(self.style.WARNING("Clearing existing data..."))
                # Fast truncate on PostgreSQL
                if is_postgres:
                    with connection.cursor() as cursor:
                        cursor.execute("TRUNCATE TABLE places_review, places_place_tags, places_place, places_type, places_tag RESTART IDENTITY CASCADE;")
                else:
                    Review.objects.all().delete()
                    Place.objects.all().delete()
                    Type.objects.all().delete()
                    Tag.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("Cleared"))

            # --------------------------------------------------------------
            # 1. Types & Tags
            # --------------------------------------------------------------
            self.stdout.write("Creating types & tags...")
            types = TypeFactory.create_batch(categories_count)
            tags = TagFactory.create_batch(tags_count)
            self.stdout.write(self.style.SUCCESS(f"{len(types)} types, {len(tags)} tags"))

            # --------------------------------------------------------------
            # 2. Users (fixed pool)
            # --------------------------------------------------------------
            self.stdout.write(f"Preparing {users_count} users...")
            users = []
            for i in range(users_count):
                user, _ = User.objects.get_or_create(
                    username=f"reviewer_{i+1}",
                    defaults={"email": f"reviewer_{i+1}@example.com"},
                )
                users.append(user)
            self.stdout.write(self.style.SUCCESS(f"{len(users)} users ready"))

            # --------------------------------------------------------------
            # 3. Generate Places in memory → bulk_create
            # --------------------------------------------------------------
            self.stdout.write(f"Generating {places_count} places in memory...")
            place_objs = []
            for _ in range(places_count):
                name = fake.company() if random.random() > 0.4 else fake.street_name()
                lat, lon = coordinates_on_land(country)

                place_objs.append(
                    Place(
                        name=name[:250],
                        description=fake.paragraph(nb_sentences=3),
                        type=random.choice(types),
                        phone=fake.phone_number()[:30],
                        website=f"{slugify(name)[:40]}.com",
                        verified=random.random() > 0.25,
                        latitude=Decimal(str(round(lat, 6))),
                        longitude=Decimal(str(round(lon, 6))),
                    )
                )

            self.stdout.write("Bulk inserting places...")
            created_places = Place.objects.bulk_create(
                place_objs,
                batch_size=batch_size,
                # ignore_conflicts=True  # uncomment if you re-run often
            )
            self.stdout.write(self.style.SUCCESS(f"Created {len(created_places)} places"))

            # --------------------------------------------------------------
            # 4. Bulk insert Many-to-Many relations
            # --------------------------------------------------------------
            self.stdout.write("Assigning tags (bulk)...")
            ThroughModel = Place.tags.through
            m2m_objs = []

            for place in created_places:
                chosen = random.sample(tags, k=random.randint(2, min(4, len(tags))))
                for tag in chosen:
                    m2m_objs.append(
                        ThroughModel(place_id=place.pk, tag_id=tag.pk)
                    )

            # PostgreSQL handles large bulk_create very well
            ThroughModel.objects.bulk_create(
                m2m_objs,
                batch_size=batch_size,
                ignore_conflicts=True,
            )
            self.stdout.write(self.style.SUCCESS(f"Assigned {len(m2m_objs)} tag relations"))

            # --------------------------------------------------------------
            # 5. Reviews – pure bulk_create + strict integer ratings
            # --------------------------------------------------------------
            self.stdout.write("Creating reviews (strict integer ratings 1-5)...")
            review_objs = []
            created_count = 0

            for place in created_places:
                n = max(0, int(random.gauss(reviews_per_place, 1.2)))

                for _ in range(n):
                    # === STRICT INTEGER ONLY ===
                    rating = random.choices(
                        [1, 2, 3, 4, 5],
                        weights=[5, 10, 20, 35, 30]  # realistic distribution
                    )[0]  # pure Python int

                    review_objs.append(
                        Review(
                            place=place,
                            user=random.choice(users),
                            rating=rating,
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
                        self.stdout.write(f"  reviews so far: {created_count}")

            if review_objs:
                Review.objects.bulk_create(review_objs, batch_size=batch_size)
                created_count += len(review_objs)

            self.stdout.write(self.style.SUCCESS(f"Created {created_count} reviews"))

            # --------------------------------------------------------------
            # Final stats + rating verification
            # --------------------------------------------------------------
            self.stdout.write("\n--- Final Statistics ---")
            self.stdout.write(f"Types     : {Type.objects.count()}")
            self.stdout.write(f"Tags      : {Tag.objects.count()}")
            self.stdout.write(f"Places    : {Place.objects.count()}")
            self.stdout.write(f"Reviews   : {Review.objects.count()}")
            self.stdout.write(f"Users     : {User.objects.count()}")

            bad = Review.objects.exclude(rating__in=[1, 2, 3, 4, 5]).count()
            if bad:
                self.stdout.write(self.style.ERROR(f"WARNING: {bad} non-integer ratings found!"))
            else:
                self.stdout.write(self.style.SUCCESS("All ratings are clean integers (1-5)"))

        finally:
            # Recreate indexes if we dropped them
            if is_postgres and dropped_indexes:
                self.stdout.write(self.style.WARNING("Recreating indexes..."))
                with connection.cursor() as cursor:
                    # Recreate the original indexes from the model
                    cursor.execute("""
                        CREATE INDEX IF NOT EXISTS places_place_type_id 
                        ON places_place (type_id);
                    """)
                    cursor.execute("""
                        CREATE INDEX IF NOT EXISTS places_place_latitude_longitude 
                        ON places_place (latitude, longitude);
                    """)
                    # verified already has db_index=True
                    cursor.execute("""
                        CREATE INDEX IF NOT EXISTS places_place_verified 
                        ON places_place (verified);
                    """)
                self.stdout.write(self.style.SUCCESS("Indexes recreated"))