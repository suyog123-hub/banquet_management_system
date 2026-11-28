import pytest
from django.urls import reverse
from app_booking.models import Bookingmodel
from datetime import date, timedelta


@pytest.mark.django_db
class TestBooking:
    def test_booking_list_authenticated(self, api_client, user):
        api_client.force_authenticate(user=user)
        url = reverse('booking')
        response = api_client.get(url)
        assert response.status_code == 200

    def test_booking_create(self, api_client, user):
        api_client.force_authenticate(user=user)
        url = reverse('booking')
        data = {
            'name': 'Test Booking',
            'booking_time': (date.today() + timedelta(days=7)).isoformat(),
            'contact': '9841234567',
            'event': 'wedding',
            'number_of_guest': 100,
            'email': 'test@example.com',
            'details': 'Test booking details for the event',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 201

    def test_booking_create_past_date(self, api_client, user):
        api_client.force_authenticate(user=user)
        url = reverse('booking')
        data = {
            'name': 'Test Booking',
            'booking_time': (date.today() - timedelta(days=1)).isoformat(),
            'contact': '9841234567',
            'event': 'wedding',
            'number_of_guest': 100,
            'email': 'test@example.com',
            'details': 'Test booking details for the event',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 400
