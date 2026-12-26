---
layout: doc
outline: [2, 3]
---

This page lists the sturcture of seattle application, and the files used to build it.

[[toc]]

## Models

This application has two database models, Category and Place.

### Category

This model has three fields.

* `name`: This field represents the name of the category.
* `color`: This field represents the color of the category.
* `user`: This field represents a Many-To-One relationship linked to the `User` model (each `user` can have many `Categories`).

The model's `save()` method uses the `normalize_text` function from the `core` application, to help with making sure the category name is unique.

```python
from django.db import models
from django.contrib.auth import get_user_model

from backend.core.utils import normalize_text

User = get_user_model()


class Category(models.Model):
    """Model definition for Category."""
    name = models.CharField(max_length=100, unique=True)
    color = models.CharField(max_length=7, default="#3388ff")
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="categories",
    )
    class Meta:
        """Meta definition for Category."""

        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

    def __str__(self):
        """Unicode representation of Category."""
        return self.name

    def save(self, *args, **kwargs):
        if self.name:
            self.name = normalize_text(self.name)
        super().save(*args, **kwargs)

```
### Place

This model only has 10 fields.

* `name`: This field represent the name of each place.
* `description`: This field represent the description of each place.
* `latitude`: This field represent the longitude of each place.
* `longitude`: This field represent the longitude of each place.
* `pinned`: This field is used to check if the user wants to pin the place.
* `facorite`: This field is used to check if the user wants to favorite the place.
* `category`: This field represents a Many-To-One relationship linked to the `Category` model (each `Category` can be used in one `Place`)
* `user`: This field represents a Many-To-One relationship linked to the `User` model (each `user` can have many `Categories`).
* `created_at`: A timestamp field that displays when the place is created.
* `updated_at`: A timestamp field that displays when the place is updated.

This model also has a `coordinates` property, that is used to retrn a pair of [latitude, longitude] ready to use with web mapping libraries.

```python
class Place(models.Model):
    """Model definition for Place."""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    latitude  = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    pinned = models.BooleanField(default=False)
    favorite = models.BooleanField(default=False)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="places",
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="places",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def coordinates(self):
        """Return a pair of coordinates."""
        return [float(self.latitude), float(self.longitude)]
```

* Full `backend/places/models.py` code

```python
from django.db import models
from django.contrib.auth import get_user_model

from backend.core.utils import normalize_text

User = get_user_model()


class Category(models.Model):
    """Model definition for Category."""
    name = models.CharField(max_length=100, unique=True)
    color = models.CharField(max_length=7, default="#3388ff")
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="categories",
    )
    class Meta:
        """Meta definition for Category."""

        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

    def __str__(self):
        """Unicode representation of Category."""
        return self.name

    def save(self, *args, **kwargs):
        if self.name:
            self.name = normalize_text(self.name)
        super().save(*args, **kwargs)


class Place(models.Model):
    """Model definition for Place."""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    latitude  = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    pinned = models.BooleanField(default=False)
    favorite = models.BooleanField(default=False)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="places",
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="places",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def coordinates(self):
        """Return a pair of coordinates."""
        return [float(self.latitude), float(self.longitude)]
```