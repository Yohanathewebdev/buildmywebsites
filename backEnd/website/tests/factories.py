from django.contrib.auth import get_user_model

from website.models import Order, OrderFeedback, Service

User = get_user_model()


def create_user(email="user@example.com", username="user", password="pass12345", **kwargs):
    return User.objects.create_user(email=email, username=username, password=password, **kwargs)


def create_admin(email="admin@example.com", username="admin", password="pass12345", **kwargs):
    return User.objects.create_superuser(
        email=email, username=username, password=password, **kwargs
    )


def create_service(title="Landing page", type="bronze", price=100, **kwargs):
    return Service.objects.create(
        title=title,
        type=type,
        description=kwargs.pop("description", "A simple landing page"),
        price=price,
        **kwargs,
    )


def create_order(user, service=None, **kwargs):
    return Order.objects.create(user=user, service=service or create_service(), **kwargs)


def create_feedback(order, rating=5, comment="Great work"):
    return OrderFeedback.objects.create(
        order=order, user=order.user, rating=rating, comment=comment
    )
