import pytest
from django.urls import reverse
from app_blog.models import BlogCategory, Content
from datetime import date


@pytest.mark.django_db
class TestBlogCategory:
    def test_category_list(self, api_client):
        url = reverse('category-list')
        response = api_client.get(url)
        assert response.status_code == 200

    def test_category_create_admin(self, api_client, admin_user):
        api_client.force_authenticate(user=admin_user)
        url = reverse('category-list')
        data = {'title': 'Wedding Tips'}
        response = api_client.post(url, data, format='json')
        assert response.status_code == 201


@pytest.mark.django_db
class TestBlogContent:
    def test_content_list(self, api_client):
        url = reverse('content')
        response = api_client.get(url)
        assert response.status_code == 200
