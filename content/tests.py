from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from .models import Post, Subscription
from datetime import timedelta
from django.utils import timezone
import json

User = get_user_model()


class UserRegistrationTestCase(TestCase):
    """Тесты регистрации пользователя"""

    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('register')

    def test_registration_success(self):
        """Успешная регистрация"""
        data = {
            'phone_number': '+79991234567',
            'password': 'testpass123',
            'username': 'testuser'
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertTrue(User.objects.filter(phone_number='+79991234567').exists())

    def test_registration_invalid_phone(self):
        """Регистрация с неверным номером телефона"""
        data = {
            'phone_number': 'invalid',
            'password': 'testpass123',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_short_password(self):
        """Регистрация с коротким паролем"""
        data = {
            'phone_number': '+79991234567',
            'password': 'short',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class PostTestCase(TestCase):
    """Тесты для записей"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            phone_number='+79991234567',
            password='testpass123'
        )
        self.free_post = Post.objects.create(
            author=self.user,
            title='Free Post',
            content='Free content',
            access_type=Post.FREE
        )
        self.paid_post = Post.objects.create(
            author=self.user,
            title='Paid Post',
            content='Paid content',
            access_type=Post.PAID
        )

    def test_list_posts_anonymous(self):
        """Анонимный пользователь видит только бесплатные записи"""
        response = self.client.get(reverse('post-list-create'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        posts = response.data.get('results', response.data)
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0]['access_type'], Post.FREE)

    def test_list_posts_authenticated(self):
        """Авторизованный пользователь видит только бесплатные записи без подписки"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse('post-list-create'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        posts = response.data.get('results', response.data)
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0]['access_type'], Post.FREE)

    def test_list_posts_subscribed(self):
        """Пользователь с подпиской видит все записи"""
        self.user.is_subscribed = True
        self.user.subscription_expires_at = timezone.now() + timedelta(days=30)
        self.user.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse('post-list-create'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        posts = response.data.get('results', response.data)
        self.assertEqual(len(posts), 2)

    def test_create_post_authenticated(self):
        """Авторизованный пользователь может создать запись"""
        self.client.force_authenticate(user=self.user)
        data = {
            'title': 'New Post',
            'content': 'New content',
            'access_type': Post.FREE
        }
        response = self.client.post(reverse('post-list-create'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Post.objects.filter(title='New Post').exists())

    def test_create_post_anonymous(self):
        """Анонимный пользователь не может создать запись"""
        data = {
            'title': 'New Post',
            'content': 'New content',
            'access_type': Post.FREE
        }
        response = self.client.post(reverse('post-list-create'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_paid_post_content_hidden(self):
        """Контент платной записи скрыт для пользователя без подписки"""
        response = self.client.get(reverse('post-detail', args=[self.paid_post.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('необходима подписка', response.data['content'])

    def test_paid_post_content_visible(self):
        """Контент платной записи виден для пользователя с подпиской"""
        self.user.is_subscribed = True
        self.user.subscription_expires_at = timezone.now() + timedelta(days=30)
        self.user.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse('post-detail', args=[self.paid_post.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['content'], 'Paid content')


class AuthenticationTestCase(TestCase):
    """Тесты аутентификации"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            phone_number='+79991234567',
            password='testpass123'
        )
        self.token_url = reverse('token_obtain_pair')
        self.profile_url = reverse('profile')

    def test_login_success(self):
        """Успешный вход"""
        data = {
            'phone_number': '+79991234567',
            'password': 'testpass123'
        }
        response = self.client.post(self.token_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_invalid_credentials(self):
        """Вход с неверными данными"""
        data = {
            'phone_number': '+79991234567',
            'password': 'wrongpassword'
        }
        response = self.client.post(self.token_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_authenticated(self):
        """Получение профиля авторизованным пользователем"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['phone_number'], '+79991234567')

    def test_profile_anonymous(self):
        """Анонимный пользователь не может получить профиль"""
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class SubscriptionTestCase(TestCase):
    """Тесты подписки"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            phone_number='+79991234567',
            password='testpass123'
        )
        self.checkout_url = reverse('create-checkout')
        self.subscriptions_url = reverse('my-subscriptions')

    def test_checkout_authenticated(self):
        """Авторизованный пользователь может создать checkout сессию"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.checkout_url)
        # Может вернуть ошибку если Stripe не настроен, но не 401
        self.assertNotEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_checkout_anonymous(self):
        """Анонимный пользователь не может создать checkout сессию"""
        response = self.client.post(self.checkout_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_my_subscriptions_authenticated(self):
        """Авторизованный пользователь может получить список подписок"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.subscriptions_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)

    def test_my_subscriptions_anonymous(self):
        """Анонимный пользователь не может получить список подписок"""
        response = self.client.get(self.subscriptions_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ModelTestCase(TestCase):
    """Тесты моделей"""

    def setUp(self):
        self.user = User.objects.create_user(
            phone_number='+79991234567',
            password='testpass123'
        )

    def test_user_creation(self):
        """Создание пользователя"""
        self.assertEqual(str(self.user), '+79991234567')
        self.assertFalse(self.user.is_subscribed)

    def test_post_creation(self):
        """Создание записи"""
        post = Post.objects.create(
            author=self.user,
            title='Test Post',
            content='Test content',
            access_type=Post.FREE
        )
        self.assertEqual(str(post), 'Test Post (Бесплатная)')
        self.assertEqual(post.author, self.user)

    def test_subscription_creation(self):
        """Создание подписки"""
        subscription = Subscription.objects.create(
            user=self.user,
            stripe_payment_intent_id='pi_test123',
            amount=10.00,
            currency='USD',
            status='completed',
            expires_at=timezone.now() + timedelta(days=30)
        )
        self.assertIn('+79991234567', str(subscription))
        self.assertEqual(subscription.user, self.user)


