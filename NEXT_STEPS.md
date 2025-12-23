# Следующие шаги после запуска Docker Compose

## ✅ Шаг 1: Проверка статуса контейнеров

Убедитесь, что оба контейнера запущены:
```powershell
docker compose ps
```

Должны быть запущены:
- `photo_editor_web-db-1` (PostgreSQL) - статус: healthy
- `photo_editor_web-web-1` (Django) - статус: running

## ✅ Шаг 2: Выполнение миграций

Миграции должны выполняться автоматически через `entrypoint.sh`, но если их нет, выполните:

```powershell
docker compose exec web python manage.py migrate
```

## ✅ Шаг 3: Создание суперпользователя (опционально)

Для доступа к админ-панели Django:

```powershell
docker compose exec web python manage.py createsuperuser
```

Введите:
- Номер телефона (например: +79991234567)
- Пароль (минимум 8 символов)
- Подтверждение пароля

## ✅ Шаг 4: Открытие сайта

Откройте в браузере:
- **Главная страница**: http://localhost:8000
- **Админ-панель**: http://localhost:8000/admin/

## ✅ Шаг 5: Проверка работы

1. Зарегистрируйтесь на сайте (http://localhost:8000/register/)
2. Создайте запись (http://localhost:8000/posts/create/)
3. Проверьте просмотр записей (http://localhost:8000/posts/)

## 🔧 Полезные команды

### Просмотр логов
```powershell
docker compose logs web
docker compose logs db
```

### Остановка контейнеров
```powershell
docker compose down
```

### Перезапуск контейнеров
```powershell
docker compose restart
```

### Выполнение команд в контейнере
```powershell
docker compose exec web python manage.py <команда>
```

### Создание миграций (если изменили модели)
```powershell
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
```

### Запуск тестов
```powershell
docker compose exec web python manage.py test
```

## ⚠️ Если что-то не работает

1. Проверьте логи: `docker compose logs web`
2. Убедитесь, что порты 8000 и 5432 не заняты другими приложениями
3. Перезапустите контейнеры: `docker compose restart`

