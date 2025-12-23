# Настройка DNS в Docker Desktop

## Проблема: Ошибка JSON при добавлении DNS

Если вы видите ошибку:
```
Unexpected non-whitespace character after JSON at position 124
```

Это означает, что в конфигурации Docker Engine уже есть JSON, и нужно правильно его отредактировать.

## Решение 1: Правильное редактирование JSON

1. Откройте Docker Desktop → Settings → Docker Engine
2. Посмотрите на текущий JSON (он может быть пустым `{}` или содержать другие настройки)
3. Добавьте DNS в существующий JSON объект

### Если JSON пустой или содержит только `{}`:

Замените на:
```json
{
  "dns": ["8.8.8.8", "8.8.4.4", "1.1.1.1"]
}
```

### Если JSON уже содержит настройки:

Например, если у вас есть:
```json
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  }
}
```

Добавьте DNS в этот же объект:
```json
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "dns": ["8.8.8.8", "8.8.4.4", "1.1.1.1"]
}
```

**Важно:** 
- Не создавайте два отдельных JSON объекта
- Добавьте запятую после последнего свойства перед `dns`
- Убедитесь, что все скобки правильно закрыты

## Решение 2: Через файл конфигурации (альтернативный способ)

1. Закройте Docker Desktop
2. Найдите файл конфигурации:
   - Windows: `%USERPROFILE%\.docker\daemon.json`
   - Или: `C:\Users\ВашеИмя\.docker\daemon.json`
3. Откройте файл в текстовом редакторе (если его нет, создайте)
4. Добавьте или отредактируйте JSON:
   ```json
   {
     "dns": ["8.8.8.8", "8.8.4.4", "1.1.1.1"]
   }
   ```
5. Сохраните файл
6. Запустите Docker Desktop

## Решение 3: Через PowerShell (автоматическое)

Создайте файл `setup_docker_dns.ps1` и выполните:

```powershell
# Создаем директорию если её нет
$dockerConfigPath = "$env:USERPROFILE\.docker"
if (-not (Test-Path $dockerConfigPath)) {
    New-Item -ItemType Directory -Path $dockerConfigPath
}

# Путь к файлу конфигурации
$configFile = "$dockerConfigPath\daemon.json"

# Читаем существующий конфиг или создаем новый
if (Test-Path $configFile) {
    $config = Get-Content $configFile | ConvertFrom-Json
} else {
    $config = @{}
}

# Добавляем DNS
$config.dns = @("8.8.8.8", "8.8.4.4", "1.1.1.1")

# Сохраняем
$config | ConvertTo-Json -Depth 10 | Set-Content $configFile

Write-Host "DNS настройки добавлены. Перезапустите Docker Desktop."
```

Запустите скрипт от имени администратора:
```powershell
.\setup_docker_dns.ps1
```

## Проверка настройки

После применения настроек:

1. Перезапустите Docker Desktop
2. Проверьте, что DNS применился:
   ```powershell
   docker info | Select-String -Pattern "DNS"
   ```

## Альтернативные DNS серверы

Если Google DNS (8.8.8.8) не работает, попробуйте:

- Cloudflare: `1.1.1.1`, `1.0.0.1`
- OpenDNS: `208.67.222.222`, `208.67.220.220`
- Yandex DNS: `77.88.8.8`, `77.88.8.1`

Пример с Cloudflare:
```json
{
  "dns": ["1.1.1.1", "1.0.0.1"]
}
```

## Если ничего не помогает

Используйте запуск проекта без Docker (см. README.md, раздел "Запуск без Docker").


