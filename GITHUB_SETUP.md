# Инструкция по загрузке проекта на GitHub

## Шаг 1: Инициализация Git репозитория (если еще не инициализирован)

```powershell
git init
```

## Шаг 2: Добавление всех файлов

```powershell
git add .
```

## Шаг 3: Первый коммит

```powershell
git commit -m "Initial commit: Content Platform - платформа для публикации платного контента"
```

## Шаг 4: Создание репозитория на GitHub

1. Перейдите на https://github.com/doboleshev
2. Нажмите кнопку **"New"** или **"+"** → **"New repository"**
3. Заполните форму:
   - **Repository name**: `content-platform` (или другое имя)
   - **Description**: "Платформа для публикации платного контента с поддержкой Stripe"
   - **Visibility**: Public или Private (на ваше усмотрение)
   - **НЕ** отмечайте "Add a README file" (у нас уже есть)
   - **НЕ** добавляйте .gitignore (у нас уже есть)
   - **НЕ** добавляйте лицензию (или добавьте, если нужно)
4. Нажмите **"Create repository"**

## Шаг 5: Подключение локального репозитория к GitHub

После создания репозитория GitHub покажет инструкции. Выполните:

```powershell
git remote add origin https://github.com/doboleshev/content-platform.git
```

(Замените `content-platform` на имя вашего репозитория)

## Шаг 6: Отправка кода на GitHub

```powershell
git branch -M main
git push -u origin main
```

## Шаг 7: Проверка

Откройте https://github.com/doboleshev/content-platform (или ваше имя репозитория) и убедитесь, что код загружен.

## Дополнительные настройки

### Добавление описания репозитория

В настройках репозитория можно добавить:
- **Topics** (теги): `django`, `postgresql`, `stripe`, `jwt`, `bootstrap`, `docker`, `content-platform`
- **Website**: URL вашего сайта (если есть)
- **Description**: "Платформа для публикации платного контента с регистрацией по телефону и оплатой через Stripe"

### Настройка .gitignore

Убедитесь, что `.gitignore` включает:
- `venv/`
- `__pycache__/`
- `*.pyc`
- `.env`
- `db.sqlite3`
- `staticfiles/`
- `media/`

### Добавление лицензии (опционально)

Если хотите добавить лицензию:

```powershell
# Создайте файл LICENSE (например, MIT License)
# Или используйте GitHub интерфейс для добавления лицензии
```

## Структура проекта для GitHub

Убедитесь, что в репозитории есть:
- ✅ `README.md` - описание проекта
- ✅ `requirements.txt` - зависимости
- ✅ `docker-compose.yml` - конфигурация Docker
- ✅ `Dockerfile` - образ Docker
- ✅ `.gitignore` - исключения для Git
- ✅ `QUICKSTART.md` - быстрый старт
- ✅ Все исходные файлы проекта

## Важные файлы, которые НЕ должны попасть в Git

Убедитесь, что эти файлы в `.gitignore`:
- `.env` - переменные окружения с секретами
- `db.sqlite3` - локальная база данных
- `venv/` - виртуальное окружение
- `*.pyc` - скомпилированные Python файлы
- `__pycache__/` - кэш Python

## После загрузки

1. Обновите README.md с правильными ссылками (если нужно)
2. Добавьте badges (значки) в README.md (опционально)
3. Создайте Issues для отслеживания задач
4. Настройте GitHub Actions для CI/CD (опционально)

