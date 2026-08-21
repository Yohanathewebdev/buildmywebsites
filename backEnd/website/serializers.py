import os

from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import Service, ServiceImage, Order, OrderFeedback

ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".doc", ".docx", ".png", ".jpg", ".jpeg"}
MAX_DOCUMENT_SIZE = 10 * 1024 * 1024  # 10 MB

# =========================
# Service Serializers
# =========================

class ServiceImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceImage
        fields = ["id", "image", "caption"]


class ServicePublicSerializer(serializers.ModelSerializer):
    images = ServiceImageSerializer(many=True, read_only=True)

    class Meta:
        model = Service
        fields = [
            "id",
            "title",
            "type",
            "description",
            "duration",
            "price",
            "currency",
            "images",
        ]


class ServicePrivateSerializer(serializers.ModelSerializer):
    images = ServiceImageSerializer(many=True, read_only=True)

    class Meta:
        model = Service
        fields = [
            "id",
            "title",
            "type",
            "description",
            "duration",
            "price",
            "currency",
            "images",
        ]


# =========================
# User Serializers
# =========================

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "username", "full_name"]


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ["email", "username", "full_name", "password"]

    def validate_password(self, value):
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages))
        return value

    def create(self, validated_data):
        # ✅ Uses Django's create_user to hash password properly
        return User.objects.create_user(**validated_data)


# =========================
# Authentication Serializer
# =========================

from django.contrib.auth import authenticate
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class EmailAuthTokenSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        user = authenticate(email=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("Account is disabled.")

        attrs["user"] = user
        return attrs
# =========================
# Order Serializers
# =========================

class OrderSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    service = ServicePublicSerializer(read_only=True)

    class Meta:
        model = Order
        fields = "__all__"


class OrderCreateSerializer(serializers.ModelSerializer):
    def validate_document(self, document):
        if document is None:
            return document

        extension = os.path.splitext(document.name)[1].lower()
        if extension not in ALLOWED_DOCUMENT_EXTENSIONS:
            raise serializers.ValidationError(
                "Unsupported file type. Allowed: "
                + ", ".join(sorted(ALLOWED_DOCUMENT_EXTENSIONS))
            )

        if document.size > MAX_DOCUMENT_SIZE:
            raise serializers.ValidationError("File is larger than the 10 MB limit.")

        return document

    class Meta:
        model = Order
        fields = [
            "service",
            "contact_phone",
            "description",
            "document",
        ]

    def create(self, validated_data):
        # ✅ Automatically assign current user
        request = self.context.get("request")
        return Order.objects.create(user=request.user, **validated_data)


class OrderFeedbackSerializer(serializers.ModelSerializer):
    rating = serializers.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = OrderFeedback
        fields = [
            "id",
            "order",
            "rating",
            "comment",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate(self, data):
        order = data["order"]
        request = self.context.get("request")

        if order.user != request.user:
            raise serializers.ValidationError("Not your order.")

        if order.status != "completed":
            raise serializers.ValidationError("Order not completed.")

        if hasattr(order, "feedback"):
            raise serializers.ValidationError("Feedback already submitted.")

        return data
