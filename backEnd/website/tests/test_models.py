from django.db.utils import IntegrityError
from django.test import TestCase

from website.models import ServiceImage
from website.tests.factories import (
    create_feedback,
    create_order,
    create_service,
    create_user,
)


class UserModelTests(TestCase):
    def test_str_is_email(self):
        user = create_user(email="jane@example.com")
        self.assertEqual(str(user), "jane@example.com")

    def test_email_is_unique(self):
        create_user(email="dup@example.com", username="first")
        with self.assertRaises(IntegrityError):
            create_user(email="dup@example.com", username="second")

    def test_authenticates_with_email(self):
        user = create_user(email="login@example.com")
        self.assertEqual(user.USERNAME_FIELD, "email")
        self.assertEqual(user.get_username(), "login@example.com")

    def test_full_name_defaults_to_blank(self):
        self.assertEqual(create_user().full_name, "")


class ServiceModelTests(TestCase):
    def test_str_includes_title_and_type(self):
        service = create_service(title="Shop", type="gold")
        self.assertEqual(str(service), "Shop (gold)")

    def test_defaults(self):
        service = create_service()
        self.assertEqual(service.duration, "2 days")
        self.assertEqual(service.currency, "USD")

    def test_explicit_currency_and_duration(self):
        service = create_service(currency="TSH", duration="5 days")
        self.assertEqual(service.currency, "TSH")
        self.assertEqual(service.duration, "5 days")


class ServiceImageModelTests(TestCase):
    def test_str_references_service_title(self):
        service = create_service(title="Portfolio")
        image = ServiceImage.objects.create(service=service, image="service_images/logo.png")
        self.assertEqual(str(image), "Image for Portfolio")

    def test_related_name_on_service(self):
        service = create_service()
        ServiceImage.objects.create(service=service, image="service_images/logo.png")
        self.assertEqual(service.images.count(), 1)

    def test_deleted_with_service(self):
        service = create_service()
        ServiceImage.objects.create(service=service, image="service_images/logo.png")
        service.delete()
        self.assertEqual(ServiceImage.objects.count(), 0)


class OrderModelTests(TestCase):
    def test_str_uses_full_name_when_present(self):
        user = create_user(full_name="Jane Doe")
        order = create_order(user, create_service(title="Blog"))
        self.assertEqual(str(order), "Jane Doe - Blog")

    def test_str_falls_back_to_email(self):
        user = create_user(email="nameless@example.com")
        order = create_order(user, create_service(title="Blog"))
        self.assertEqual(str(order), "nameless@example.com - Blog")

    def test_defaults(self):
        order = create_order(create_user())
        self.assertEqual(order.status, "pending")
        self.assertEqual(order.contact_phone, "+255742461917")
        self.assertFalse(order.document)
        self.assertIsNotNone(order.created_at)

    def test_related_name_on_user(self):
        user = create_user()
        create_order(user)
        self.assertEqual(user.orders.count(), 1)


class OrderFeedbackModelTests(TestCase):
    def setUp(self):
        self.user = create_user()
        self.order = create_order(self.user, status="completed")

    def test_str_includes_order_id(self):
        feedback = create_feedback(self.order)
        self.assertEqual(str(feedback), f"Feedback for Order #{self.order.id}")

    def test_one_feedback_per_order(self):
        create_feedback(self.order)
        with self.assertRaises(IntegrityError):
            create_feedback(self.order, rating=1)

    def test_accessible_through_order_feedback_relation(self):
        feedback = create_feedback(self.order, comment="Nice")
        self.order.refresh_from_db()
        self.assertEqual(self.order.feedback, feedback)
        self.assertEqual(self.order.feedback.comment, "Nice")
