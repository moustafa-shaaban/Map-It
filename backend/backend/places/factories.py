# factories.py

from decimal import Decimal
import random
import factory
from factory.django import DjangoModelFactory
from faker import Faker
from django.contrib.auth import get_user_model
from django.utils.text import slugify

from backend.core.utils import normalize_text
from .models import Type, Place, Tag, Review

fake = Faker()
User = get_user_model()


def coordinates_on_land(country_code=None):
    if country_code:
        result = fake.local_latlng(country_code=country_code)
        if result is None:
            raise ValueError(f"No location data available for country: {country_code}")
        return result[0], result[1]
    lat, lon = fake.location_on_land(coords_only=True)
    return lat, lon


class TypeFactory(DjangoModelFactory):
    class Meta:
        model = Type
        django_get_or_create = ("name",)

    name = factory.Iterator([
        "Restaurant", "Cafe", "Park", "Hotel",
        "Shopping Mall", "Library", "Cinema", "Gym", "Hospital", "School",
    ])

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        if "name" in kwargs:
            kwargs["name"] = normalize_text(kwargs["name"])
        return super()._create(model_class, *args, **kwargs)


class TagFactory(DjangoModelFactory):
    class Meta:
        model = Tag
        django_get_or_create = ("name",)

    name = factory.Iterator([
        "Family-friendly", "Pet-friendly", "Wheelchair accessible",
        "Free Wi-Fi", "Parking available", "Outdoor seating",
        "Vegetarian options", "Vegan options", "Organic",
        "Budget-friendly", "Luxury", "Open 24 Hour",
    ])

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        if "name" in kwargs:
            kwargs["name"] = normalize_text(kwargs["name"])
        return super()._create(model_class, *args, **kwargs)


# ReviewFactory is optional now – we mostly use bulk_create
class ReviewFactory(DjangoModelFactory):
    class Meta:
        model = Review

    place = factory.SubFactory("backend.places.factories.PlaceFactory")  # rarely used
    user = factory.LazyFunction(lambda: User.objects.order_by("?").first())
    rating = factory.Faker("random_int", min=1, max=5)
    comment = factory.LazyAttribute(
        lambda _: fake.sentences(nb=random.randint(0, 2))
        if random.random() < 0.65 else ""
    )