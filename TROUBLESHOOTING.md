# Решение проблем

## Проблема: Не удается подключиться к Docker Hub

### Ошибка:
```
failed to resolve reference "docker.io/library/postgres:15": failed to do request: Head "https://registry-1.docker.io/v2/library/postgres/manifests/15": dialing registry-1.docker.io:443 container via direct connection because Docker Desktop has no HTTPS proxy: connecting to registry-1.docker.io:443: dial tcp: lookup registry-1.docker.io: no such host
```

### Решения:

#### 1. Проверка интернет-соединения

Убедитесь, что у вас есть активное интернет-соединение:
```powershell
ping registry-1.docker.io
```

#### 2. Настройка DNS в Docker Desktop

1. Откройте Docker Desktop
2. Перейдите в **Settings** (Настройки) → **Docker Engine**
3. Добавьте DNS серверы в конфигурацию:
   ```json
   {
     "dns": ["8.8.8.8", "8.8.4.4", "1.1.1.1"]
   }
   ```
4. Нажмите **Apply & Restart**

#### 3. Настройка DNS в Windows

1. Откройте **Панель управления** → **Сеть и Интернет** → **Центр управления сетями и общим доступом**
2. Нажмите на ваше активное подключение
3. Выберите **Свойства** → **Протокол Интернета версии 4 (TCP/IPv4)**
4. Выберите **Использовать следующие адреса DNS-серверов**:
   - Предпочитаемый: `8.8.8.8`
   - Альтернативный: `8.8.4.4`
5. Нажмите **OK** и перезапустите Docker Desktop

#### 4. Перезапуск WSL 2

```powershell
# Откройте PowerShell от имени администратора
wsl --shutdown
# Затем перезапустите Docker Desktop
```

#### 5. Использование альтернативного реестра (временное решение)

Если проблема сохраняется, можно использовать альтернативный реестр или локальные образы.

#### 6. Проверка прокси/файрвола

Если вы используете прокси или корпоративный файрвол:
1. Откройте Docker Desktop → Settings → Resources → Proxies
2. Настройте прокси, если требуется
3. Убедитесь, что файрвол не блокирует Docker

#### 7. Очистка DNS кэша Windows

```powershell
# Откройте PowerShell от имени администратора
ipconfig /flushdns
```

#### 8. Перезапуск сетевых служб

```powershell
# Откройте PowerShell от имени администратора
net stop docker
net start docker
# Или перезапустите Docker Desktop вручную
```

### Альтернативное решение: Использование локальной базы данных

Если проблема с Docker Hub сохраняется, можно временно использовать SQLite для разработки:

1. Измените `content_platform/settings.py`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.sqlite3',
           'NAME': BASE_DIR / 'db.sqlite3',
       }
   }
   ```

2. Запустите миграции:
   ```powershell
   python manage.py migrate
   ```

3. Запустите сервер:
   ```powershell
   python manage.py runserver
   ```

**Примечание:** SQLite подходит только для разработки. Для продакшена используйте PostgreSQL.

## Проблема: WSL 2 не запускается

### Решение:
```powershell
# Откройте PowerShell от имени администратора
wsl --install
# Перезагрузите компьютер
```

## Проблема: Docker Desktop не запускается

### Решение:
1. Убедитесь, что WSL 2 установлен и обновлен
2. Проверьте, что виртуализация включена в BIOS
3. Переустановите Docker Desktop

## Проблема: Порты уже заняты

Если порты 8000 или 5432 заняты, измените их в `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Вместо 8000:8000
  - "5433:5432"  # Вместо 5432:5432
```

## Проблема: Ошибки миграций

```powershell
# Удалите все миграции (кроме __init__.py) в content/migrations/
# Затем создайте их заново:
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
```

## Проблема: Проблемы с правами доступа

На Windows обычно не возникает, но если есть проблемы:
```powershell
# Убедитесь, что файлы не заблокированы антивирусом
# Добавьте папку проекта в исключения антивируса
```


