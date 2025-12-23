# Установка Docker Desktop для Windows

## Шаг 1: Проверка системных требований

- Windows 10 64-bit: Pro, Enterprise, или Education (Build 19041 или выше)
- Windows 11 64-bit: Home или Pro версия 21H2 или выше
- Включена функция Hyper-V и Containers в Windows
- WSL 2 включен (устанавливается автоматически с Docker Desktop)

## Шаг 2: Скачивание Docker Desktop

1. Перейдите на официальный сайт: https://www.docker.com/products/docker-desktop/
2. Нажмите "Download for Windows"
3. Скачайте установщик `Docker Desktop Installer.exe`

## Шаг 3: Установка

1. Запустите установщик `Docker Desktop Installer.exe`
2. Следуйте инструкциям мастера установки
3. Убедитесь, что опция "Use WSL 2 instead of Hyper-V" отмечена (рекомендуется)
4. После установки перезагрузите компьютер, если потребуется

## Шаг 4: Запуск Docker Desktop

1. Найдите Docker Desktop в меню "Пуск"
2. Запустите приложение
3. Дождитесь полной загрузки (иконка Docker появится в системном трее)
4. При первом запуске может потребоваться принять лицензионное соглашение

## Шаг 5: Проверка установки

Откройте PowerShell или Command Prompt и выполните:

```powershell
docker --version
```

Должна отобразиться версия Docker, например:
```
Docker version 24.0.0, build abc123
```

Проверьте Docker Compose:

```powershell
docker compose version
```

Или для старых версий:

```powershell
docker-compose --version
```

## Шаг 6: Настройка (опционально)

1. Откройте Docker Desktop
2. Перейдите в Settings (Настройки)
3. Настройте ресурсы (CPU, память) по необходимости
4. В разделе "General" убедитесь, что "Use the WSL 2 based engine" включен

## Решение проблем

### Проблема: "WSL 2 installation is incomplete"

Решение:
1. Откройте PowerShell от имени администратора
2. Выполните:
   ```powershell
   wsl --install
   ```
3. Перезагрузите компьютер
4. Запустите Docker Desktop снова

### Проблема: "Hardware assisted virtualization and data execution protection must be enabled"

Решение:
1. Перезагрузите компьютер
2. Войдите в BIOS/UEFI
3. Включите Virtualization Technology (VT-x) или AMD-V
4. Включите Data Execution Prevention (DEP)

### Проблема: Docker не запускается

Решение:
1. Убедитесь, что WSL 2 установлен:
   ```powershell
   wsl --status
   ```
2. Обновите WSL 2:
   ```powershell
   wsl --update
   ```
3. Перезапустите Docker Desktop

## Дополнительная информация

- Официальная документация: https://docs.docker.com/desktop/install/windows-install/
- Форум поддержки: https://forums.docker.com/

## После установки

После успешной установки Docker Desktop вы можете запустить проект:

```powershell
# Для новых версий Docker (Docker Desktop 3.0+)
docker compose up --build

# Или для старых версий
docker-compose up --build
```


