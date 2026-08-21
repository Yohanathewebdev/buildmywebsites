from django.test import TestCase

from website.auth_website import EmailBackend as ModelEmailBackend
from website.backends import EmailBackend
from website.tests.factories import create_user


class EmailBackendTests(TestCase):
    """website.backends.EmailBackend authenticates on the ``email`` kwarg."""

    def setUp(self):
        self.backend = EmailBackend()
        self.user = create_user(email="jane@example.com", password="secret123")

    def test_authenticates_with_correct_credentials(self):
        self.assertEqual(
            self.backend.authenticate(None, email="jane@example.com", password="secret123"),
            self.user,
        )

    def test_rejects_wrong_password(self):
        self.assertIsNone(
            self.backend.authenticate(None, email="jane@example.com", password="wrong")
        )

    def test_rejects_unknown_email(self):
        self.assertIsNone(
            self.backend.authenticate(None, email="nobody@example.com", password="secret123")
        )

    def test_returns_none_when_email_missing(self):
        self.assertIsNone(self.backend.authenticate(None, password="secret123"))

    def test_returns_none_when_password_missing(self):
        self.assertIsNone(self.backend.authenticate(None, email="jane@example.com"))

    def test_get_user_returns_user(self):
        self.assertEqual(self.backend.get_user(self.user.pk), self.user)

    def test_get_user_returns_none_for_unknown_pk(self):
        self.assertIsNone(self.backend.get_user(self.user.pk + 999))


class ModelEmailBackendTests(TestCase):
    """website.auth_website.EmailBackend accepts email as ``username`` too."""

    def setUp(self):
        self.backend = ModelEmailBackend()
        self.user = create_user(email="jane@example.com", password="secret123")

    def test_authenticates_with_email_as_username(self):
        self.assertEqual(
            self.backend.authenticate(None, username="jane@example.com", password="secret123"),
            self.user,
        )

    def test_authenticates_with_email_kwarg(self):
        self.assertEqual(
            self.backend.authenticate(None, email="jane@example.com", password="secret123"),
            self.user,
        )

    def test_rejects_wrong_password(self):
        self.assertIsNone(
            self.backend.authenticate(None, username="jane@example.com", password="wrong")
        )

    def test_rejects_unknown_email(self):
        self.assertIsNone(
            self.backend.authenticate(None, username="nobody@example.com", password="secret123")
        )

    def test_returns_none_without_identifier_or_password(self):
        self.assertIsNone(self.backend.authenticate(None, password="secret123"))
        self.assertIsNone(self.backend.authenticate(None, username="jane@example.com"))

    def test_rejects_inactive_user(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        self.assertIsNone(
            self.backend.authenticate(None, username="jane@example.com", password="secret123")
        )
