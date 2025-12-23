# Инструкция по запуску проекта

## После успешного запуска `docker compose up --build`

### 1. Выполните миграции базы данных

Откройте новый терминал PowerShell и выполните:

```powershell
docker compose exec web python manage.py migrate
```

### 2. Создайте суперпользователя (для админ-панели)

```powershell
docker compose exec web python manage.py createsuperuser
```

Введите:
- **Номер телефона**: +79991234567 (или любой другой)
- **Пароль**: (минимум 8 символов)
- **Подтверждение пароля**: (тот же пароль)

### 3. Откройте сайт в браузере

- **Главная страница**: http://localhost:8000
- **Админ-панель**: http://localhost:8000/admin/

### 4. Начните использовать платформу

1. **Зарегистрируйтесь**: http://localhost:8000/register/
   - Введите номер телефона (например: +79991234567)
   - Придумайте пароль
   
2. **Создайте запись**: http://localhost:8000/posts/create/
   - Войдите в систему
   - Создайте бесплатную или платную запись
   
3. **Просмотрите записи**: http://localhost:8000/posts/
   - Бесплатные записи видны всем
   - Платные записи видны только подписчикам

## Полезные команды

### Просмотр логов
```powershell
docker compose logs -f web
```

### Остановка контейнеров
```powershell
docker compose down
```

### Перезапуск
```powershell
docker compose restart
```

### Выполнение команд Django
```powershell
docker compose exec web python manage.py <команда>
```

## Если что-то не работает

1. Проверьте, что контейнеры запущены:
   ```powershell
   docker compose ps
   ```

2. Проверьте логи:
   ```powershell
   docker compose logs web
   ```

3. Пересоберите контейнеры:
   ```powershell
   docker compose down
   docker compose up --build
   ```

