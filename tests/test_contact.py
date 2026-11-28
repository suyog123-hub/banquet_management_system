import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestContact:
    def test_contact_create(self, api_client):
        url = reverse('contact')
        data = {
            'name': 'Test User',
            'email': 'test@example.com',
            'phone': '9841234567',
            'message': 'This is a test message for the contact form.',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 200

    def test_contact_create_invalid_phone(self, api_client):
        url = reverse('contact')
        data = {
            'name': 'Test User',
            'email': 'test@example.com',
            'phone': '123',
            'message': 'This is a test message.',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 400
