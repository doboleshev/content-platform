# Быстрый старт

## Запуск проекта

1. **Клонируйте репозиторий** (если используется Git)

2. **Убедитесь, что Docker Desktop установлен и запущен**

3. **Запустите проект**:
   ```bash
   # Для новых версий Docker (Docker Desktop 3.0+)
   docker compose up --build
   
   # Или для старых версий
   docker-compose up --build
   ```

3. **Откройте браузер**:
   ```
   http://localhost:8000
   ```

## Первые шаги

1. **Зарегистрируйтесь** по номеру телефона (например: +79991234567)
2. **Создайте запись** (бесплатную или платную)
3. **Оформите подписку** для доступа к платному контенту (требуется настройка Stripe)

## Настройка Stripe (для тестирования платежей)

1. Зарегистрируйтесь на [Stripe](https://stripe.com)
2. Получите тестовые ключи из [Stripe Dashboard](https://dashboard.stripe.com/test/apikeys)
3. Создайте файл `.env` в корне проекта:
   ```env
   STRIPE_PUBLISHABLE_KEY=pk_test_...
   STRIPE_SECRET_KEY=sk_test_...
   STRIPE_WEBHOOK_SECRET=whsec_...
   ```
4. Перезапустите контейнеры:
   ```bash
   # Для новых версий Docker
   docker compose down
   docker compose up
   
   # Или для старых версий
   docker-compose down
   docker-compose up
   ```

## Админ-панель

1. Создайте суперпользователя:
   ```bash
   # Для новых версий Docker
   docker compose exec web python manage.py createsuperuser
   
   # Или для старых версий
   docker-compose exec web python manage.py createsuperuser
   ```
2. Откройте: http://localhost:8000/admin/

## Тестирование

```bash
# Для новых версий Docker
docker compose exec web python manage.py test

# Или для старых версий
docker-compose exec web python manage.py test
```

## Остановка проекта

```bash
# Для новых версий Docker
docker compose down

# Или для старых версий
docker-compose down
```

Для удаления всех данных (включая базу данных):
```bash
# Для новых версий Docker
docker compose down -v

# Или для старых версий
docker-compose down -v
```

