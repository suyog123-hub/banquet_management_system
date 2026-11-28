import pytest
from rest_framework.test import APIClient
from app_accounts.models import User


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='TestPass123',
        role='user',
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username='staffuser',
        email='staff@example.com',
        password='StaffPass123',
        role='staff',
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username='adminuser',
        email='admin@example.com',
        password='AdminPass123',
        role='admin',
        is_staff=True,
    )


@pytest.fixture
def superadmin_user(db):
    return User.objects.create_superuser(
        username='superadmin',
        email='super@example.com',
        password='SuperPass123',
        role='superadmin',
    )
