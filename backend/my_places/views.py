from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from neapolitan.views import CRUDView

from .models import Place, Category
from .forms import PlaceForm, CategoryForm


class CategoryView(LoginRequiredMixin, CRUDView):
    model = Category
    fields = ["name", "color"]
    form_class = CategoryForm

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class PlaceView(LoginRequiredMixin, CRUDView):
    model = Place
    fields = ["name", "description", "latitude", "longitude", "pinned", "favorite", "category"]
    form_class = PlaceForm

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)