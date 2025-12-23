from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


class UserManager(BaseUserManager):
    """Менеджер для пользователя с phone_number как USERNAME_FIELD"""
    
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('Номер телефона обязателен')
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(phone_number, password, **extra_fields)


class User(AbstractUser):
    """Пользователь с регистрацией по номеру телефона"""
    username = models.CharField(max_length=150, blank=True, null=True, unique=True)
    phone_number = PhoneNumberField(unique=True, verbose_name='Номер телефона')
    email = models.EmailField(blank=True, null=True, verbose_name='Email')
    is_subscribed = models.BooleanField(default=False, verbose_name='Активная подписка')
    subscription_expires_at = models.DateTimeField(null=True, blank=True, verbose_name='Подписка истекает')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    objects = UserManager()
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-created_at']

    def __str__(self):
        return str(self.phone_number)


class Post(models.Model):
    """Запись (публикация)"""
    FREE = 'free'
    PAID = 'paid'
    ACCESS_CHOICES = [
        (FREE, 'Бесплатная'),
        (PAID, 'Платная'),
    ]

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts', verbose_name='Автор')
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    content = models.TextField(verbose_name='Содержание')
    access_type = models.CharField(max_length=10, choices=ACCESS_CHOICES, default=FREE, verbose_name='Тип доступа')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        verbose_name = 'Запись'
        verbose_name_plural = 'Записи'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_access_type_display()})"


class Subscription(models.Model):
    """Подписка пользователя"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions', verbose_name='Пользователь')
    stripe_payment_intent_id = models.CharField(max_length=255, unique=True, verbose_name='Stripe Payment Intent ID')
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Сумма')
    currency = models.CharField(max_length=3, default='USD', verbose_name='Валюта')
    status = models.CharField(max_length=50, verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    expires_at = models.DateTimeField(verbose_name='Истекает')

    class Meta:
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.phone_number} - {self.status}"

