from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from website.models import Order, OrderFeedback, Service, User
from website.tests.factories import (
    create_admin,
    create_feedback,
    create_order,
    create_service,
    create_user,
)


class ApiTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def authenticate(self, user):
        self.client.force_authenticate(user=user)
        return user


class HomeAndRootTests(ApiTestCase):
    def test_home_returns_welcome_text(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("BuildMyWebsite", response.content.decode())

    def test_api_root_links_to_services_and_users(self):
        response = self.client.get(reverse("api-root"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("/api/services/", response.data["services"])
        self.assertIn("/users/", response.data["users"])


class ServiceListTests(ApiTestCase):
    payload = {"title": "Shop", "type": "gold", "description": "desc", "price": 500}

    def test_anonymous_can_list_services(self):
        create_service(title="Landing page")
        response = self.client.get(reverse("service-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([s["title"] for s in response.data], ["Landing page"])

    def test_anonymous_cannot_create_service(self):
        response = self.client.post(reverse("service-list"), self.payload)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Service.objects.count(), 0)

    def test_regular_user_cannot_create_service(self):
        self.authenticate(create_user())
        response = self.client.post(reverse("service-list"), self.payload)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_service(self):
        self.authenticate(create_admin())
        response = self.client.post(reverse("service-list"), self.payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Service.objects.get().title, "Shop")

    def test_serializer_class_depends_on_authentication(self):
        from website.serializers import ServicePrivateSerializer, ServicePublicSerializer
        from website.views import ServiceList

        view = ServiceList()
        view.request = type("R", (), {"user": create_user()})()
        self.assertIs(view.get_serializer_class(), ServicePrivateSerializer)

        from django.contrib.auth.models import AnonymousUser

        view.request = type("R", (), {"user": AnonymousUser()})()
        self.assertIs(view.get_serializer_class(), ServicePublicSerializer)


class ServiceDetailTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.service = create_service(title="Blog")
        self.url = reverse("service-detail", args=[self.service.id])

    def test_anonymous_can_retrieve_service(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Blog")

    def test_missing_service_returns_404(self):
        response = self.client.get(reverse("service-detail", args=[self.service.id + 999]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_regular_user_cannot_update_service(self):
        self.authenticate(create_user())
        response = self.client.patch(self.url, {"title": "Hacked"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_update_and_delete_service(self):
        self.authenticate(create_admin())

        response = self.client.patch(self.url, {"title": "Updated"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.service.refresh_from_db()
        self.assertEqual(self.service.title, "Updated")

        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Service.objects.count(), 0)


class UserViewTests(ApiTestCase):
    def test_user_list_requires_admin(self):
        response = self.client.get(reverse("user-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        self.authenticate(create_user())
        self.assertEqual(
            self.client.get(reverse("user-list")).status_code, status.HTTP_403_FORBIDDEN
        )

    def test_admin_sees_users_newest_first(self):
        first = create_user(email="first@example.com", username="first")
        admin = create_admin()
        self.authenticate(admin)

        response = self.client.get(reverse("user-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([u["id"] for u in response.data], [admin.id, first.id])

    def test_registration_is_open_and_hashes_password(self):
        response = self.client.post(
            reverse("user-register"),
            {
                "email": "new@example.com",
                "username": "new",
                "full_name": "New User",
                "password": "secret123",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)
        self.assertTrue(User.objects.get(email="new@example.com").check_password("secret123"))

    def test_user_detail_requires_authentication(self):
        user = create_user()
        url = reverse("user-detail", args=[user.id])
        self.assertEqual(self.client.get(url).status_code, status.HTTP_401_UNAUTHORIZED)

        self.authenticate(user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], user.email)


class AdminToggleUserViewTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.target = create_user()
        self.url = f"/admin/users/{self.target.id}/toggle/"

    def test_requires_admin(self):
        self.assertEqual(self.client.patch(self.url).status_code, status.HTTP_401_UNAUTHORIZED)

        self.authenticate(create_user(email="other@example.com", username="other"))
        self.assertEqual(self.client.patch(self.url).status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_toggles_active_flag_both_ways(self):
        self.authenticate(create_admin())

        response = self.client.patch(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data, {"id": self.target.id, "email": self.target.email, "is_active": False}
        )
        self.target.refresh_from_db()
        self.assertFalse(self.target.is_active)

        self.assertTrue(self.client.patch(self.url).data["is_active"])

    def test_admin_accounts_cannot_be_toggled(self):
        admin = create_admin()
        self.authenticate(admin)

        response = self.client.patch(f"/admin/users/{admin.id}/toggle/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        admin.refresh_from_db()
        self.assertTrue(admin.is_active)

    def test_unknown_user_returns_404(self):
        self.authenticate(create_admin())
        response = self.client.patch(f"/admin/users/{self.target.id + 999}/toggle/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class CustomAuthTokenTests(ApiTestCase):
    url = "/users/login/"

    def setUp(self):
        super().setUp()
        self.user = create_user(
            email="jane@example.com", password="secret123", full_name="Jane Doe"
        )

    def test_valid_credentials_return_token_and_profile(self):
        response = self.client.post(
            self.url, {"email": "jane@example.com", "password": "secret123"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["token"], Token.objects.get(user=self.user).key)
        self.assertEqual(
            [response.data["user_id"], response.data["email"], response.data["full_name"]],
            [self.user.id, "jane@example.com", "Jane Doe"],
        )
        self.assertFalse(response.data["is_admin"])

    def test_token_is_reused_across_logins(self):
        first = self.client.post(self.url, {"email": "jane@example.com", "password": "secret123"})
        second = self.client.post(self.url, {"email": "jane@example.com", "password": "secret123"})
        self.assertEqual(first.data["token"], second.data["token"])
        self.assertEqual(Token.objects.count(), 1)

    def test_admin_flag_is_reported(self):
        create_admin(email="root@example.com", password="secret123")
        response = self.client.post(
            self.url, {"email": "root@example.com", "password": "secret123"}
        )
        self.assertTrue(response.data["is_admin"])

    def test_invalid_credentials_are_rejected(self):
        response = self.client.post(self.url, {"email": "jane@example.com", "password": "nope"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Token.objects.exists())

    def test_disabled_account_is_rejected(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        response = self.client.post(
            self.url, {"email": "jane@example.com", "password": "secret123"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Account is disabled", str(response.data))

    def test_issued_token_authenticates_requests(self):
        token = self.client.post(
            self.url, {"email": "jane@example.com", "password": "secret123"}
        ).data["token"]

        client = APIClient(HTTP_AUTHORIZATION=f"Token {token}")
        response = client.get(reverse("user-detail", args=[self.user.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class OrderViewTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.user = create_user()
        self.service = create_service()

    def test_create_requires_authentication(self):
        response = self.client.post(reverse("order-create"), {"service": self.service.id})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_order_is_created_for_logged_in_user(self):
        self.authenticate(self.user)
        response = self.client.post(
            reverse("order-create"),
            {
                "service": self.service.id,
                "contact_phone": "+255700000000",
                "description": "Please build it",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        order = Order.objects.get()
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.contact_phone, "+255700000000")

    def test_my_orders_only_returns_own_orders_newest_first(self):
        older = create_order(self.user, self.service)
        newer = create_order(self.user, self.service)
        create_order(create_user(email="other@example.com", username="other"), self.service)

        self.authenticate(self.user)
        response = self.client.get(reverse("my-orders"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([o["id"] for o in response.data], [newer.id, older.id])

    def test_my_orders_requires_authentication(self):
        self.assertEqual(
            self.client.get(reverse("my-orders")).status_code, status.HTTP_401_UNAUTHORIZED
        )

    def test_order_list_is_admin_only(self):
        create_order(self.user, self.service)

        self.authenticate(self.user)
        self.assertEqual(
            self.client.get(reverse("order-list")).status_code, status.HTTP_403_FORBIDDEN
        )

        self.authenticate(create_admin())
        response = self.client.get(reverse("order-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_admin_can_update_order_status(self):
        order = create_order(self.user, self.service)
        url = reverse("order-update", args=[order.id])

        self.authenticate(self.user)
        self.assertEqual(
            self.client.patch(url, {"status": "completed"}).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.authenticate(create_admin())
        response = self.client.patch(url, {"status": "completed"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        order.refresh_from_db()
        self.assertEqual(order.status, "completed")


class AdminDashboardStatsViewTests(ApiTestCase):
    def test_requires_admin(self):
        url = reverse("admin-dashboard")
        self.assertEqual(self.client.get(url).status_code, status.HTTP_401_UNAUTHORIZED)

        self.authenticate(create_user())
        self.assertEqual(self.client.get(url).status_code, status.HTTP_403_FORBIDDEN)

    def test_counts_users_services_and_orders_by_status(self):
        user = create_user()
        service = create_service()
        create_order(user, service)
        create_order(user, service, status="completed")
        create_order(user, service, status="in_progress")

        self.authenticate(create_admin())
        response = self.client.get(reverse("admin-dashboard"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "totalUsers": 2,
                "totalServices": 1,
                "totalOrders": 3,
                "pendingOrders": 1,
                "completedOrders": 1,
            },
        )


class OrderFeedbackViewTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.user = create_user()
        self.order = create_order(self.user, status="completed")

    def test_create_requires_authentication(self):
        response = self.client.post(
            reverse("order-feedback-create"), {"order": self.order.id, "rating": 5}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_feedback_is_saved_for_request_user(self):
        self.authenticate(self.user)
        response = self.client.post(
            reverse("order-feedback-create"),
            {"order": self.order.id, "rating": 4, "comment": "Solid"},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        feedback = OrderFeedback.objects.get()
        self.assertEqual(feedback.user, self.user)
        self.assertEqual(feedback.rating, 4)

    def test_cannot_review_someone_elses_order(self):
        self.authenticate(create_user(email="other@example.com", username="other"))
        response = self.client.post(
            reverse("order-feedback-create"), {"order": self.order.id, "rating": 4}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Not your order.", str(response.data))

    def test_admin_feedback_list_is_admin_only(self):
        create_feedback(self.order)

        self.authenticate(self.user)
        self.assertEqual(
            self.client.get(reverse("admin-feedback-list")).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.authenticate(create_admin())
        response = self.client.get(reverse("admin-feedback-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
