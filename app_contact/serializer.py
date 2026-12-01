from .models import Contact
from rest_framework import serializers
import re


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = '__all__'

    def validate_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Name must be at least 2 characters.")
        return value.strip()

    def validate_email(self, value):
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', value):
            raise serializers.ValidationError("Invalid email format.")
        return value.lower()

    def validate_phone(self, value):
        pattern = r'^9\d{9}$'
        if not re.match(pattern, value):
            raise serializers.ValidationError(
                "Invalid Nepal mobile number. Must be 10 digits starting with 9."
            )
        return value

    def validate_message(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError("Message must be at least 5 characters.")
        return value.strip()
