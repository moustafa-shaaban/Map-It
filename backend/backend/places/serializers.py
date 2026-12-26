from django.urls import reverse
from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field 
from .models import Place, Type, Tag

class TypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Type
        fields = ['id', 'name']

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']


class PlaceSerializer(serializers.ModelSerializer):
    detail_url = serializers.SerializerMethodField()

    # Nested serializers for reading
    type_details = TypeSerializer(source='type', read_only=True)
    tags_details = TagSerializer(source='tags', many=True, read_only=True)

    # Primary keys for writing
    type = serializers.PrimaryKeyRelatedField(
        queryset=Type.objects.all()
    )

    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False
    )

    avg_rating = serializers.SerializerMethodField(read_only=True)
    review_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Place
        fields = [
            'id',
            'name',
            'description',
            'type',
            'type_details',
            'tags',
            'tags_details',
            'phone',
            'website',
            'verified',
            'latitude',
            'longitude',
            'created_at',
            'detail_url',
            'avg_rating',
            'review_count',
        ]

        read_only_fields = [
            'id',
            'created_at',
            'detail_url',
            'avg_rating',
            'review_count',
            'type_details',
            'tags_details',
        ]

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_avg_rating(self, obj):
        value = getattr(obj, 'avg_rating', None)
        return float(value) if value is not None else None

    def get_review_count(self, obj):
        return getattr(obj, 'review_count', 0)

    @extend_schema_field(serializers.URLField())
    def get_detail_url(self, obj):
        return reverse(
            'places:place-detail-view',
            args=[obj.pk]
        )


# class PlaceSerializer(serializers.ModelSerializer):
#     detail_url = serializers.SerializerMethodField()
#     type = serializers.PrimaryKeyRelatedField(
#         queryset=Type.objects.all()
#     )

#     tags = serializers.PrimaryKeyRelatedField(
#         queryset=Tag.objects.all(),
#         many=True,
#         required=False
#     )
#     avg_rating = serializers.SerializerMethodField(read_only=True)
#     review_count = serializers.IntegerField(read_only=True)

#     class Meta:
#         model = Place
#         fields = [
#             'id', 'name', 'description', 'type', 'tags', 'phone', 'website',
#             'verified', 'latitude', 'longitude', 'created_at', 'detail_url',
#             'avg_rating',
#             'review_count',
#         ]
#         read_only_fields = [
#             "id",
#             "created_at",
#             "detail_url",
#             "avg_rating",
#             "review_count",
#         ]
#     @extend_schema_field(serializers.FloatField(allow_null=True))
#     def get_avg_rating(self, obj):
#         value = getattr(obj, "avg_rating", None)
#         return float(value) if value is not None else None
    
#     def get_review_count(self, obj):
#         return getattr(obj, "review_count", 0)
    
#     @extend_schema_field(serializers.URLField())
#     def get_detail_url(self, obj):
#         return reverse('places:place-detail-view', args=[obj.pk])

class PlaceListResponseSerializer(serializers.Serializer):
    places = PlaceSerializer(many=True)
    count = serializers.IntegerField()
    has_filter = serializers.BooleanField()

# class PlaceSerializer(serializers.ModelSerializer):
#     detail_url = serializers.SerializerMethodField()
#     type = TypeSerializer(read_only=True)
#     tags = TagSerializer(many=True, read_only=True)

#     class Meta:
#         model = Place
#         fields = "__all__"

#     def get_detail_url(self, obj):
#         return reverse('places:place-detail-view', args=[obj.pk])
    

# class PlaceSerializer(serializers.ModelSerializer):
#     detail_url = serializers.SerializerMethodField()
#     type_name = serializers.CharField(source='type.name', read_only=True)
#     tag_names = serializers.SerializerMethodField()

#     class Meta:
#         model = Place
#         fields = "__all__"

#     def get_detail_url(self, obj):
#         return reverse('places:place-detail-view', args=[obj.pk])
    
#     def get_tag_names(self, obj):
#         return [tag.name for tag in obj.tags.all()]