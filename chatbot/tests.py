from django.test import Client, TestCase
from django.urls import reverse
from .models import ChatRule


class ChatbotTests(TestCase):
    def setUp(self):
        ChatRule.objects.create(keyword='services', response='We offer software and data services.')
        self.client = Client()

    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_chat_api_returns_reply(self):
        response = self.client.post(
            reverse('chat_api'),
            data='{"message":"Tell me about your services"}',
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('reply', response.json())
