from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Event, Registration

User = get_user_model()


class EventSerializer(serializers.ModelSerializer):
    spots_left = serializers.IntegerField(read_only=True)

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "location",
            "start_time", "capacity", "spots_left",
        ]


class RegistrationSerializer(serializers.ModelSerializer):
    event = EventSerializer(read_only=True)  # show full event details inline

    class Meta:
        model = Registration
        fields = ["id", "event", "status", "created_at", "cancelled_at"]


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    def validate_password(self, value):
        validate_password(value)  # Django's built-in strength checks
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)  # hashes the password
