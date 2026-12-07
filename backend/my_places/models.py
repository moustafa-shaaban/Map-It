from django.db import models
from django.contrib.auth import get_user_model

from backend.core.utils import normalize_text

User = get_user_model()


class Category(models.Model):
    """Model definition for Category."""
    name = models.CharField(max_length=100)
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

        constraints = [
            models.UniqueConstraint(
                fields=["user", "name"],
                name="unique_category_name_per_user",
            )
        ]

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

    def can_modify(self, user):
        if not user or not user.is_authenticated:
            return False
        return self.user_id == user.id

    @property
    def coordinates(self):
        """Return a pair of coordinates."""
        return [float(self.latitude), float(self.longitude)]