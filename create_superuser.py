#!/usr/bin/env python
"""Скрипт для создания суперпользователя"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'content_platform.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Создание суперпользователя
phone_number = '+79991234567'
password = 'admin1234'

if User.objects.filter(phone_number=phone_number).exists():
    print(f'Пользователь с номером {phone_number} уже существует')
else:
    User.objects.create_superuser(
        phone_number=phone_number,
        password=password,
        username=phone_number
    )
    print(f'Суперпользователь создан!')
    print(f'Номер телефона: {phone_number}')
    print(f'Пароль: {password}')

