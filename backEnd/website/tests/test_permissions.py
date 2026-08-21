from django.contrib.auth.models import AnonymousUser
from django.test import TestCase
from rest_framework.test import APIRequestFactory

from website.permisions import IsAdminOrReadOnly
from website.tests.factories import create_admin, create_user


class IsAdminOrReadOnlyTests(TestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.permission = IsAdminOrReadOnly()

    def check(self, method, user, path="/api/services/"):
        request = getattr(self.factory, method)(path)
        request.user = user
        return self.permission.has_permission(request, view=None)

    def test_safe_methods_allowed_for_anonymous(self):
        for method in ("get", "head", "options"):
            with self.subTest(method=method):
                self.assertTrue(self.check(method, AnonymousUser()))

    def test_unsafe_methods_denied_for_anonymous(self):
        for method in ("post", "put", "patch", "delete"):
            with self.subTest(method=method):
                self.assertFalse(self.check(method, AnonymousUser()))

    def test_unsafe_methods_denied_for_regular_user(self):
        self.assertFalse(self.check("post", create_user()))

    def test_unsafe_methods_allowed_for_staff(self):
        self.assertTrue(self.check("post", create_admin()))
