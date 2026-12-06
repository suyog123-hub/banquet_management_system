import pytest
from django.urls import reverse

from app_accounts.models import User


@pytest.mark.django_db
class TestUserManagerRoles:
    def test_created_admin_is_not_superuser(self, superadmin_user):
        admin = User.objects.create_admin(
            creator=superadmin_user,
            username='newadmin',
            email='newadmin@example.com',
            password='AdminPass123',
        )
        assert admin.role == 'admin'
        assert admin.is_staff is True
        assert admin.is_superuser is False

    def test_created_staff_is_not_superuser(self, superadmin_user):
        staff = User.objects.create_staff(
            creator=superadmin_user,
            username='newstaff',
            email='newstaff@example.com',
            password='StaffPass123',
        )
        assert staff.role == 'staff'
        assert staff.is_staff is True
        assert staff.is_superuser is False


@pytest.mark.django_db
class TestRegisterUser:
    def test_register_success(self, api_client):
        url = reverse('register')
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'username': 'johndoe',
            'email': 'john@example.com',
            'password': 'SecurePass1',
            'confirm_password': 'SecurePass1',
            'role': 'user',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 201
        assert response.data['success'] is True

    def test_register_password_mismatch(self, api_client):
        url = reverse('register')
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'username': 'johndoe',
            'email': 'john@example.com',
            'password': 'SecurePass1',
            'confirm_password': 'DifferentPass1',
            'role': 'user',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 400

    def test_register_weak_password(self, api_client):
        url = reverse('register')
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'username': 'johndoe',
            'email': 'john@example.com',
            'password': 'weak',
            'confirm_password': 'weak',
            'role': 'user',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 400


@pytest.mark.django_db
class TestLogin:
    def test_login_success(self, api_client, user):
        url = reverse('login')
        data = {'username': 'testuser', 'password': 'TestPass123'}
        response = api_client.post(url, data, format='json')
        assert response.status_code == 200
        assert response.data['success'] is True
        assert 'access' in response.data['data']

    def test_login_invalid_credentials(self, api_client, user):
        url = reverse('login')
        data = {'username': 'testuser', 'password': 'WrongPass123'}
        response = api_client.post(url, data, format='json')
        assert response.status_code == 400

    def test_login_missing_fields(self, api_client):
        url = reverse('login')
        response = api_client.post(url, {}, format='json')
        assert response.status_code == 400


@pytest.mark.django_db
class TestUserViews:
    def test_user_list_authenticated(self, api_client, user):
        api_client.force_authenticate(user=user)
        url = reverse('user-list')
        response = api_client.get(url)
        assert response.status_code == 200

    def test_user_list_unauthenticated(self, api_client):
        url = reverse('user-list')
        response = api_client.get(url)
        assert response.status_code in (401, 403)
