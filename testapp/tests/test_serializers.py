from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo
from testapp.serializers import TodoSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        data = {"title": "Valid Todo", "is_completed": True}
        serializer = TodoSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        todo = serializer.save()
        self.assertEqual(todo.title, "Valid Todo")
        self.assertEqual(todo.is_completed, True)

    def test_serializer_invalid_data(self):
        data = {"title": "", "is_completed": False}
        serializer = TodoSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)

    def test_serializer_special_characters(self):
        data = {"title": "!@#$%^&*()_+", "is_completed": False}
        serializer = TodoSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        todo = serializer.save()
        self.assertEqual(todo.title, "!@#$%^&*()_+")

    def test_serializer_max_length(self):
        data = {"title": "a" * 200, "is_completed": False}
        serializer = TodoSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        todo = serializer.save()
        self.assertEqual(todo.title, "a" * 200)

    def test_serializer_title_too_long(self):
        data = {"title": "a" * 201, "is_completed": False}
        serializer = TodoSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)