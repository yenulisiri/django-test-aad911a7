from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Todo
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client

        self.list_url = reverse("todolistapiview")
        self.detail_url = lambda pk: reverse("tododetailapiview", args=[pk])

    def test_get_endpoint(self):
        Todo.objects.create(title="Todo 1", is_completed=False)
        Todo.objects.create(title="Todo 2", is_completed=True)

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        todo = Todo.objects.first()
        detail_response = self.client.get(self.detail_url(todo.pk))
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_response.data["title"], "Todo 1")
        self.assertEqual(detail_response.data["is_completed"], False)

    def test_post_endpoint(self):
        data = {"title": "New Todo", "is_completed": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 1)
        self.assertEqual(Todo.objects.first().title, "New Todo")

    def test_post_endpoint_empty_title(self):
        data = {"title": "", "is_completed": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)

    def test_post_endpoint_title_too_long(self):
        data = {"title": "a" * 201, "is_completed": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)

    def test_post_endpoint_special_characters(self):
        data = {"title": "!@#$%^&", "is_completed": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 1)
        self.assertEqual(Todo.objects.first().title, "!@#$%^&")

    def test_put_endpoint(self):
        todo = Todo.objects.create(title="Old Todo", is_completed=False)
        data = {"title": "Updated Todo", "is_completed": True}
        response = self.client.put(self.detail_url(todo.pk), data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        todo.refresh_from_db()
        self.assertEqual(todo.title, "Updated Todo")
        self.assertEqual(todo.is_completed, True)

    def test_put_endpoint_not_found(self):
        response = self.client.put(self.detail_url(999), {"title": "test", "is_completed": True}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_endpoint_empty_title(self):
        todo = Todo.objects.create(title="Old Todo", is_completed=False)
        data = {"title": "", "is_completed": True}
        response = self.client.put(self.detail_url(todo.pk), data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)
        todo.refresh_from_db()
        self.assertEqual(todo.title, "Old Todo") # Title should not have changed

    def test_delete_endpoint(self):
        todo = Todo.objects.create(title="Todo to delete", is_completed=False)
        response = self.client.delete(self.detail_url(todo.pk))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Todo.objects.count(), 0)

    def test_delete_endpoint_not_found(self):
        response = self.client.delete(self.detail_url(999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_get_endpoint_no_todos(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)