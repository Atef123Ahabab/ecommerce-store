from rest_framework import serializers
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "is_staff", "role"]

    def get_role(self, obj):
        if getattr(obj, "is_staff", False) or getattr(obj, "is_superuser", False):
            return "ADMIN"
        profile = getattr(obj, "profile", None)
        return getattr(profile, "role", None)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        from .models import Profile
        Profile.objects.get_or_create(user=user)
        return user
