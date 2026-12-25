from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("id", "email", "password", "is_staff")
        read_only_fields = ("is_staff",)
        extra_kwargs = {"password": {"write_only": True}}

    def validate(self, attrs):
        """
        Validate password using Django's built-in validators
        and return validated data
        """
        if "password" not in attrs:
            return attrs

        if self.instance is None:
            email = attrs["email"]
        else:
            email = attrs.get("email", self.instance.email)

        user = get_user_model()(email=email)
        validate_password(attrs["password"], user)

        return attrs

    def create(self, validated_data):
        """Create a new user with hashed password and return it"""
        return get_user_model().objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        """Update a user, set the password correctly and return it"""
        password = validated_data.pop("password", None)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save()

        return user
