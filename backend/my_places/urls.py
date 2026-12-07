from django.urls import path

from .views import CategoryView, PlaceView


urlpatterns = [
    *CategoryView.get_urls(),
    *PlaceView.get_urls(),
]