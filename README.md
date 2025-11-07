# Incident Management API

API-сервис для учёта инцидентов. Позволяет создавать, просматривать и обновлять статусы инцидентов.

## Технологии

- Python 3.8+
- FastAPI
- SQLite

## Установка и запуск

```shell
# Установка зависимостей
pip install -r requirements.txt

# Запуск сервера
uvicorn app:app --reload

# Или через Python
python app.py
```

Сервер запустится на `http://localhost:8000`

## Эндпоинты

### 1. Создать инцидент
**POST** `/incidents`

**Тело запроса:**
```json
{
  "description": "Самокат не в сети",
  "source": "operator"
}
```

**Пример ответа:**
```json
{
  "id": 1,
  "description": "Самокат не в сети",
  "status": "open",
  "source": "operator",
  "created_at": "2024-01-15T10:30:00.123456"
}
```

### 2. Получить список инцидентов
**GET** `/incidents`

**Параметры запроса (опционально):**
- `status` - фильтр по статусу (`open`, `in_progress`, `resolved`, `closed`)

**Примеры:**
```bash
# Получить все инциденты
GET /incidents

# Получить только открытые инциденты
GET /incidents?status=open

# Получить инциденты в работе
GET /incidents?status=in_progress
```

### 3. Обновить статус инцидента
**PATCH** `/incidents/{incident_id}/status`

**Тело запроса:**
```json
{
  "status": "in_progress"
}
```

**Пример ответа:**
```json
{
  "id": 1,
  "description": "Самокат не в сети",
  "status": "in_progress",
  "source": "operator",
  "created_at": "2024-01-15T10:30:00.123456"
}
```

**Статусы:**
- `open` - открыт (по умолчанию)
- `in_progress` - в работе
- `resolved` - решён
- `closed` - закрыт

**Источники:**
- `operator` - оператор
- `monitoring` - мониторинг
- `partner` - партнёр

## Документация API

После запуска сервера доступна интерактивная документация:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`