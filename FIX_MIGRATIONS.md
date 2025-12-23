# Исправление проблемы с миграциями

## Проблема
Ошибка: `ValueError: Dependency on app with no migrations: content`

## Решение

Я создал начальную миграцию вручную. Теперь нужно:

### 1. Убедитесь, что контейнеры запущены

```powershell
docker compose up -d
```

### 2. Выполните миграции

```powershell
docker compose exec web python manage.py migrate
```

### 3. Создайте суперпользователя

```powershell
docker compose exec web python manage.py createsuperuser
```

Введите:
- Номер телефона: `+79991234567`
- Пароль: (минимум 8 символов)

### 4. Откройте сайт

- http://localhost:8000
- http://localhost:8000/admin/

## Если миграции все еще не работают

Попробуйте пересоздать миграции:

```powershell
# Удалите все миграции кроме __init__.py
docker compose exec web rm content/migrations/0*.py

# Создайте миграции заново
docker compose exec web python manage.py makemigrations

# Выполните миграции
docker compose exec web python manage.py migrate
```

