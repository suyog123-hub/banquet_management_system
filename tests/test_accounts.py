import pytest
from django.urls import reverse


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
