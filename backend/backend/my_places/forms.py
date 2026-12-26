from django import forms

from .models import Category, Place


class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category
        fields = ["name", "color"]
        widgets = {
            "color": forms.ColorInput(attrs={"class": "form-control-color"}),
        }



class PlaceForm(forms.ModelForm):

    class Meta:
        model = Place
        fields = ["name", "description", "latitude", "longitude", "pinned", "favorite", "category"]