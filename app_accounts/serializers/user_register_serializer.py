from rest_framework import serializers
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from app_accounts.models import User
from config.utils import validate_password_strength


class UserRegistrationSerializer(serializers.ModelSerializer):
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "first_name", "last_name", "username", "email",
            "password", "role", "organization", "confirm_password",
        ]
        extra_kwargs = {
            "password": {"write_only": True},
            "role": {"write_only": True},
        }

    def validate_first_name(self, value):
        if any(char.isdigit() for char in value):
            raise serializers.ValidationError("First name cannot contain numbers.")
        return value.strip().capitalize()

    def validate_last_name(self, value):
        if any(char.isdigit() for char in value):
            raise serializers.ValidationError("Last name cannot contain numbers.")
        return value.strip().capitalize()

    def validate_email(self, value):
        try:
            validate_email(value)
        except ValidationError:
            raise serializers.ValidationError("Invalid email format.")
        return value.lower()

    def validate_password(self, value):
        errors = validate_password_strength(value)
        if errors:
            raise serializers.ValidationError(errors)
        return value

    def validate(self, data):
        if data.get("password") != data.get("confirm_password"):
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )
        if data.get("role") in ("staff", "admin") and not data.get("organization"):
            raise serializers.ValidationError(
                {"organization": "Organization is required for staff/admin users."}
            )
        return data

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        role = validated_data.get("role", "user")

        if role == "staff":
            creator = self.context["request"].user
            user = User.objects.create_staff(creator=creator, **validated_data)
        elif role == "admin":
            creator = self.context["request"].user
            user = User.objects.create_admin(creator=creator, **validated_data)
        else:
            user = User.objects.create_user(**validated_data)

        return user
