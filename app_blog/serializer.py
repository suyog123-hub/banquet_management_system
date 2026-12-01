from rest_framework import serializers
from .models import BlogCategory, Content


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogCategory
        fields = '__all__'

    def validate_title(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Title must be at least 2 characters long.")
        return value.strip()


class ContentSerializer(serializers.ModelSerializer):
    category_title = serializers.CharField(source='category.title', read_only=True)

    class Meta:
        model = Content
        fields = '__all__'
        extra_kwargs = {
            "user": {"read_only": True},
        }

    def validate_heading(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Heading must be at least 2 characters long.")
        return value.strip()

    def validate_content(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError("Content must be at least 10 characters long.")
        return value.strip()

    def create(self, validated_data):
        validated_data['user'] = self.context["request"].user
        validated_data['created_by'] = self.context["request"].user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        validated_data['updated_by'] = self.context["request"].user
        return super().update(instance, validated_data)
