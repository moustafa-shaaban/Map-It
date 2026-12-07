# backend/core/factories.py
import factory
import random
from factory.django import DjangoModelFactory
from faker import Faker

from django.contrib.auth import get_user_model

from backend.core.utils import normalize_text

from .models import Category, Place

User = get_user_model()
fake = Faker()


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("username",)

    username = factory.Sequence(lambda n: f"user_{n}")
    email = factory.LazyAttribute(lambda o: f"{o.username}@example.com")
    name = factory.Faker('name')
    # first_name = factory.Faker("first_name")
    # last_name = factory.Faker("last_name")
    password = factory.PostGenerationMethodCall("set_password", "password123")


class CategoryFactory(DjangoModelFactory):
    class Meta:
        model = Category

    # name = factory.Sequence(lambda n: f"{fake.unique.word().capitalize()} {n}")
    name = factory.Sequence(
        lambda n: normalize_text(f"{fake.word()} {n}")
    )
    color = factory.Faker("hex_color")
    user = factory.SubFactory(UserFactory)


class PlaceFactory(DjangoModelFactory):
    class Meta:
        model = Place

    name = factory.LazyFunction(lambda: fake.company())
    description = factory.Faker("paragraph", nb_sentences=3)
    latitude = factory.LazyFunction(lambda: round(random.uniform(-90, 90), 6))
    longitude = factory.LazyFunction(lambda: round(random.uniform(-180, 180), 6))
    pinned = factory.Faker("boolean", chance_of_getting_true=15)
    favorite = factory.Faker("boolean", chance_of_getting_true=25)
    category = factory.SubFactory(CategoryFactory)
    user = factory.SelfAttribute("category.user")