# Content Platform - Платформа для публикации платного контента

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-4.2-green.svg)](https://www.djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

Платформа для публикации записей пользователями с поддержкой бесплатного и платного контента. Платный контент доступен только авторизованным пользователям с активной подпиской.

## 🚀 Возможности

- ✅ Публикация записей (бесплатные и платные)
- ✅ Регистрация по номеру телефона
- ✅ JWT аутентификация
- ✅ Интеграция Stripe для оплаты подписки
- ✅ Админ-панель Django
- ✅ Bootstrap фронтенд
- ✅ Docker контейнеризация
- ✅ PostgreSQL база данных

## 📋 Описание

Платформа позволяет:
- Публиковать записи (бесплатные и платные)
- Регистрироваться по номеру телефона
- Оформлять разовую подписку через Stripe для доступа к платному контенту
- Просматривать бесплатный контент без регистрации
- Просматривать платный контент только с активной подпиской

## 🛠 Технологии

- **Backend**: Django 4.2+
- **API**: Django REST Framework
- **Аутентификация**: JWT (JSON Web Tokens)
- **База данных**: PostgreSQL
- **Платежи**: Stripe
- **Фронтенд**: Bootstrap 5
- **Контейнеризация**: Docker, Docker Compose

## 📁 Структура проекта

```
content-platform/
├── content_platform/          # Настройки проекта
│   ├── settings.py            # Конфигурация Django
│   ├── urls.py               # Главные URL маршруты
│   └── ...
├── content/                  # Основное приложение
│   ├── models.py             # Модели (User, Post, Subscription)
│   ├── views.py              # API представления
│   ├── serializers.py        # Сериализаторы DRF
│   ├── urls.py               # API маршруты
│   ├── admin.py              # Админ-панель
│   ├── tests.py              # Тесты
│   └── ...
├── templates/                # HTML шаблоны
│   ├── base.html             # Базовый шаблон
│   ├── index.html            # Главная страница
│   ├── login.html            # Страница входа
│   ├── register.html         # Страница регистрации
│   ├── posts.html            # Список записей
│   ├── create_post.html      # Создание записи
│   ├── subscription.html     # Страница подписки
│   ├── profile.html          # Профиль пользователя
│   └── ...
├── docker-compose.yml        # Конфигурация Docker Compose
├── Dockerfile               # Образ Docker
├── requirements.txt         # Зависимости Python
└── README.md               # Документация
```

## 🚀 Установка и запуск

### Предварительные требования

- **Docker Desktop** (включает Docker и Docker Compose)
  - Скачать: https://www.docker.com/products/docker-desktop/
  - Для Windows: требуется WSL 2 (устанавливается автоматически с Docker Desktop)
- Git (опционально, для клонирования репозитория)

### Шаги установки

1. **Клонируйте репозиторий**:
   ```bash
   git clone https://github.com/doboleshev/content-platform.git
   cd content-platform
   ```

2. **Создайте файл `.env`** в корне проекта (опционально, для переменных окружения):
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=1
   POSTGRES_DB=content_platform
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=postgres
   STRIPE_PUBLISHABLE_KEY=pk_test_...
   STRIPE_SECRET_KEY=sk_test_...
   STRIPE_WEBHOOK_SECRET=whsec_...
   ```

3. **Установите Docker Desktop** (если еще не установлен):
   - Скачайте с [официального сайта Docker](https://www.docker.com/products/docker-desktop/)
   - Установите и запустите Docker Desktop
   - Убедитесь, что Docker запущен (иконка в системном трее)

4. **Запустите проект с помощью Docker Compose**:
   ```bash
   # Для новых версий Docker (Docker Desktop 3.0+)
   docker compose up --build
   
   # Или для старых версий (если установлен docker-compose отдельно)
   docker-compose up --build
   ```

   Это создаст и запустит:
   - PostgreSQL базу данных
   - Django веб-сервер
   - Автоматически выполнит миграции

5. **Создайте суперпользователя** (в другом терминале):
   ```bash
   # Для новых версий Docker
   docker compose exec web python manage.py createsuperuser
   
   # Или для старых версий
   docker-compose exec web python manage.py createsuperuser
   ```

   Или используйте скрипт:
   ```bash
   docker compose exec web python create_superuser.py
   ```

6. **Откройте браузер** и перейдите по адресу:
   ```
   http://localhost:8000
   ```

### Запуск без Docker

Если вы хотите запустить проект без Docker:

1. **Создайте виртуальное окружение** (рекомендуется):
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # или
   source venv/bin/activate  # Linux/Mac
   ```

2. **Установите зависимости**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Настройте базу данных**:
   
   **Вариант A: Использование SQLite (для разработки)**
   
   Временно измените `content_platform/settings.py`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.sqlite3',
           'NAME': BASE_DIR / 'db.sqlite3',
       }
   }
   ```
   
   **Вариант B: Использование PostgreSQL**
   
   Установите PostgreSQL и создайте базу данных `content_platform`, затем настройте в `settings.py`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'content_platform',
           'USER': 'postgres',
           'PASSWORD': 'your_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

4. **Выполните миграции**:
   ```bash
   python manage.py migrate
   ```

5. **Создайте суперпользователя** (опционально):
   ```bash
   python manage.py createsuperuser
   ```

6. **Запустите сервер**:
   ```bash
   python manage.py runserver
   ```

7. **Откройте браузер**: http://localhost:8000

## 💳 Настройка Stripe

1. Зарегистрируйтесь на [Stripe](https://stripe.com)
2. Получите тестовые ключи из [Stripe Dashboard](https://dashboard.stripe.com/test/apikeys)
3. Добавьте ключи в переменные окружения:
   - `STRIPE_PUBLISHABLE_KEY` - публичный ключ (pk_test_...)
   - `STRIPE_SECRET_KEY` - секретный ключ (sk_test_...)
   - `STRIPE_WEBHOOK_SECRET` - секрет webhook (whsec_...)

4. Для тестирования webhook используйте [Stripe CLI](https://stripe.com/docs/stripe-cli):
   ```bash
   stripe listen --forward-to localhost:8000/api/subscriptions/webhook/
   ```

## 📡 API Endpoints

### Аутентификация

- `POST /api/auth/register/` - Регистрация пользователя
- `POST /api/auth/token/` - Получение JWT токена
- `POST /api/auth/token/refresh/` - Обновление токена
- `GET /api/auth/profile/` - Профиль текущего пользователя

### Записи

- `GET /api/posts/` - Список записей (бесплатные для всех, платные для подписчиков)
- `POST /api/posts/` - Создание записи (требуется аутентификация)
- `GET /api/posts/<id>/` - Детали записи
- `PUT /api/posts/<id>/` - Обновление записи
- `DELETE /api/posts/<id>/` - Удаление записи

### Подписки

- `POST /api/subscriptions/checkout/` - Создание checkout сессии Stripe
- `GET /api/subscriptions/my/` - Список подписок пользователя
- `POST /api/subscriptions/webhook/` - Webhook для обработки событий Stripe

## 🧪 Тестирование

Запуск тестов:
```bash
# Для новых версий Docker
docker compose exec web python manage.py test

# Или для старых версий
docker-compose exec web python manage.py test
```

Проверка покрытия тестами:
```bash
# Для новых версий Docker
docker compose exec web coverage run --source='.' manage.py test
docker compose exec web coverage report
docker compose exec web coverage html

# Или для старых версий
docker-compose exec web coverage run --source='.' manage.py test
docker-compose exec web coverage report
docker-compose exec web coverage html
```

Покрытие тестами должно быть не менее 75%.

## 📖 Использование

### Регистрация

1. Перейдите на страницу регистрации
2. Введите номер телефона в формате +79991234567
3. Придумайте пароль (минимум 8 символов)
4. Опционально укажите имя пользователя и email

### Создание записи

1. Войдите в систему
2. Перейдите в "Создать запись"
3. Заполните заголовок и содержание
4. Выберите тип доступа (бесплатная или платная)
5. Опубликуйте запись

### Оформление подписки

1. Войдите в систему
2. Перейдите в "Подписка"
3. Нажмите "Оплатить подписку"
4. Завершите оплату через Stripe Checkout
5. После успешной оплаты подписка активируется автоматически

## 🔧 Админ-панель

Доступ к админ-панели Django:
```
http://localhost:8000/admin/
```

Используйте учетные данные суперпользователя, созданного ранее.

## 🛠 Разработка

### Создание миграций

```bash
# Для новых версий Docker
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate

# Или для старых версий
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate
```

### Сбор статики

```bash
# Для новых версий Docker
docker compose exec web python manage.py collectstatic --noinput

# Или для старых версий
docker-compose exec web python manage.py collectstatic --noinput
```

### Линтинг кода

Проект следует стандартам PEP8. Для проверки используйте:
```bash
flake8 .
```

## 🔒 Безопасность

⚠️ **Важно для продакшена:**

1. Измените `SECRET_KEY` на случайную строку
2. Установите `DEBUG=False`
3. Настройте `ALLOWED_HOSTS`
4. Используйте HTTPS
5. Настройте правильные CORS настройки
6. Используйте продакшн ключи Stripe
7. Настройте правильный webhook endpoint в Stripe Dashboard

## 📝 Лицензия

Этот проект создан в образовательных целях.

## 👤 Автор

**Denis Doboleshev**
- GitHub: [@doboleshev](https://github.com/doboleshev)

## 🤝 Вклад в проект

Вклад приветствуется! Пожалуйста, создайте Issue или Pull Request.

## 📚 Дополнительная документация

- [QUICKSTART.md](QUICKSTART.md) - Быстрый старт
- [GITHUB_SETUP.md](GITHUB_SETUP.md) - Инструкция по загрузке на GitHub
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Решение проблем
- [INSTALL_DOCKER.md](INSTALL_DOCKER.md) - Установка Docker
