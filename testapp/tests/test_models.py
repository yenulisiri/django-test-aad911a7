from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_model_creation(self):
        todo = Todo.objects.create(title="Test Todo", is_completed=True)
        self.assertEqual(todo.title, "Test Todo")
        self.assertEqual(todo.is_completed, True)

    def test_model_str_method(self):
        todo = Todo.objects.create(title="My Task")
        self.assertEqual(str(todo), "My Task")