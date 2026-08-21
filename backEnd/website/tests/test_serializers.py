from django.test import TestCase
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIRequestFactory

from website.models import ServiceImage
from website.serializers import (
    EmailAuthTokenSerializer,
    OrderCreateSerializer,
    OrderFeedbackSerializer,
    OrderSerializer,
    ServicePublicSerializer,
    UserCreateSerializer,
)
from website.tests.factories import (
    create_feedback,
    create_order,
    create_service,
    create_user,
)


class UserCreateSerializerTests(TestCase):
    payload = {
        "email": "new@example.com",
        "username": "new",
        "full_name": "New User",
        "password": "secret123",
    }

    def test_creates_user_with_hashed_password(self):
        serializer = UserCreateSerializer(data=self.payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        user = serializer.save()

        self.assertNotEqual(user.password, "secret123")
        self.assertTrue(user.check_password("secret123"))

    def test_password_is_not_echoed_back(self):
        serializer = UserCreateSerializer(data=self.payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()
        self.assertNotIn("password", serializer.data)

    def test_duplicate_email_is_rejected(self):
        create_user(email="new@example.com", username="existing")
        serializer = UserCreateSerializer(data=self.payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("email", serializer.errors)

    def test_password_is_required(self):
        payload = dict(self.payload)
        payload.pop("password")
        serializer = UserCreateSerializer(data=payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("password", serializer.errors)


class EmailAuthTokenSerializerTests(TestCase):
    def setUp(self):
        self.user = create_user(email="jane@example.com", password="secret123")

    def test_valid_credentials_expose_user(self):
        serializer = EmailAuthTokenSerializer(
            data={"email": "jane@example.com", "password": "secret123"}
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["user"], self.user)

    def test_wrong_password_is_rejected(self):
        serializer = EmailAuthTokenSerializer(
            data={"email": "jane@example.com", "password": "nope"}
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("Invalid email or password.", str(serializer.errors))

    def test_unknown_email_is_rejected(self):
        serializer = EmailAuthTokenSerializer(
            data={"email": "nobody@example.com", "password": "secret123"}
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("Invalid email or password.", str(serializer.errors))

    def test_disabled_account_is_rejected(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        serializer = EmailAuthTokenSerializer(
            data={"email": "jane@example.com", "password": "secret123"}
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("Account is disabled.", str(serializer.errors))

    def test_malformed_email_is_rejected(self):
        serializer = EmailAuthTokenSerializer(data={"email": "nope", "password": "secret123"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("email", serializer.errors)


class ServiceSerializerTests(TestCase):
    def test_nested_images_are_serialized(self):
        service = create_service()
        image = ServiceImage.objects.create(
            service=service, image="service_images/logo.png", caption="Logo"
        )

        data = ServicePublicSerializer(service).data

        self.assertEqual(data["title"], service.title)
        self.assertEqual(data["duration"], "2 days")
        self.assertEqual(data["images"], [{"id": image.id, "image": "/media/service_images/logo.png", "caption": "Logo"}])

    def test_images_are_read_only(self):
        serializer = ServicePublicSerializer(
            data={
                "title": "Shop",
                "type": "gold",
                "description": "desc",
                "price": 200,
                "images": [{"image": "x.png"}],
            }
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("images", serializer.validated_data)


class OrderCreateSerializerTests(TestCase):
    def setUp(self):
        self.user = create_user()
        self.service = create_service()
        self.request = APIRequestFactory().post("/orders/create/")
        self.request.user = self.user

    def test_assigns_request_user_to_order(self):
        serializer = OrderCreateSerializer(
            data={
                "service": self.service.id,
                "contact_phone": "+255700000000",
                "description": "Please build it",
            },
            context={"request": self.request},
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        order = serializer.save()

        self.assertEqual(order.user, self.user)
        self.assertEqual(order.service, self.service)
        self.assertEqual(order.status, "pending")

    def test_service_is_required(self):
        serializer = OrderCreateSerializer(data={}, context={"request": self.request})
        self.assertFalse(serializer.is_valid())
        self.assertIn("service", serializer.errors)


class OrderSerializerTests(TestCase):
    def test_user_and_service_are_nested_and_read_only(self):
        order = create_order(create_user(full_name="Jane"), create_service(title="Blog"))

        data = OrderSerializer(order).data

        self.assertEqual(data["user"]["full_name"], "Jane")
        self.assertEqual(data["service"]["title"], "Blog")
        self.assertEqual(data["status"], "pending")


class OrderFeedbackSerializerTests(TestCase):
    def setUp(self):
        self.user = create_user()
        self.order = create_order(self.user, status="completed")
        self.request = APIRequestFactory().post("/orders/feedback/")
        self.request.user = self.user

    def serializer(self, order=None, rating=5):
        return OrderFeedbackSerializer(
            data={"order": (order or self.order).id, "rating": rating, "comment": "Nice"},
            context={"request": self.request},
        )

    def test_valid_feedback_for_own_completed_order(self):
        serializer = self.serializer()
        self.assertTrue(serializer.is_valid(), serializer.errors)
        feedback = serializer.save(user=self.user)
        self.assertEqual(feedback.order, self.order)
        self.assertEqual(feedback.rating, 5)

    def test_rejects_other_users_order(self):
        other_order = create_order(create_user(email="other@example.com", username="other"),
                                   status="completed")
        serializer = self.serializer(order=other_order)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Not your order.", str(serializer.errors))

    def test_rejects_order_that_is_not_completed(self):
        pending_order = create_order(self.user)
        serializer = self.serializer(order=pending_order)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Order not completed.", str(serializer.errors))

    def test_rejects_duplicate_feedback(self):
        create_feedback(self.order)
        serializer = self.serializer()
        self.assertFalse(serializer.is_valid())
        self.assertIn("order", serializer.errors)

    def test_validate_rejects_order_that_already_has_feedback(self):
        create_feedback(self.order)
        self.order.refresh_from_db()
        with self.assertRaises(ValidationError) as ctx:
            self.serializer().validate({"order": self.order})
        self.assertIn("Feedback already submitted.", str(ctx.exception))

    def test_created_at_is_read_only(self):
        serializer = self.serializer()
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("created_at", serializer.validated_data)
