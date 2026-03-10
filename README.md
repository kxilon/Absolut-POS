# Справочник организаций — REST API

FastAPI + SQLAlchemy + Alembic + SQLite

---

## Структура проекта

```
org_api/
├── app/
│   ├── core/
│   │   ├── config.py      ← настройки приложения (читает .env)
│   │   ├── database.py    ← подключение к БД, сессии
│   │   └── security.py    ← проверка API ключа
│   ├── models/
│   │   └── models.py      ← модели SQLAlchemy (таблицы БД)
│   ├── schemas/
│   │   └── schemas.py     ← схемы Pydantic (валидация данных)
│   ├── routers/
│   │   ├── organizations.py ← эндпоинты /organizations
│   │   ├── buildings.py     ← эндпоинты /buildings
│   │   └── activities.py    ← эндпоинты /activities
│   └── main.py            ← точка входа, создание FastAPI app
├── alembic/
│   ├── versions/
│   │   └── 001_initial_schema.py  ← первая миграция
│   └── env.py             ← конфигурация Alembic
├── alembic.ini            ← настройки Alembic
├── seed.py                ← заполнение БД тестовыми данными
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env
```

---

## Быстрый старт (локально)

```bash
# 1. Установить зависимости
pip install -r requirements.txt

# 2. Применить миграции (создаст файл org_directory.db)
alembic upgrade head

# 3. Заполнить тестовыми данными
python seed.py

# 4. Запустить сервер
uvicorn app.main:app --reload
```

Приложение доступно на http://localhost:8000  
Документация Swagger UI: http://localhost:8000/docs  
Документация ReDoc: http://localhost:8000/redoc

---

## Быстрый старт (Docker)

```bash
# Собрать и запустить одной командой
docker-compose up --build

# Остановить
docker-compose down
```

---

## Авторизация

Все запросы требуют заголовок `X-API-Key`.

```bash
# Пример с curl
curl -H "X-API-Key: supersecretkey123" http://localhost:8000/organizations/
```

В Swagger UI нажми кнопку **Authorize** и введи ключ.

---

## API эндпоинты

### Организации (`/organizations`)

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/organizations/` | Список всех организаций |
| GET | `/organizations/{id}` | Организация по ID |
| GET | `/organizations/by-building/{id}` | Организации в здании |
| GET | `/organizations/by-activity/{id}` | Организации по виду деятельности (с деревом) |
| GET | `/organizations/search?name=...` | Поиск по названию |
| POST | `/organizations/in-radius` | Организации в радиусе от точки |
| POST | `/organizations/in-rectangle` | Организации в прямоугольной области |
| POST | `/organizations/` | Создать организацию |

### Здания (`/buildings`)

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/buildings/` | Список всех зданий |
| GET | `/buildings/{id}` | Здание по ID |
| POST | `/buildings/` | Создать здание |

### Деятельности (`/activities`)

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/activities/` | Дерево всех видов деятельности |
| POST | `/activities/` | Создать вид деятельности |

---

## Примеры запросов

### Поиск в радиусе 5 км
```json
POST /organizations/in-radius
{
  "latitude": 55.7558,
  "longitude": 37.6173,
  "radius_km": 5
}
```

### Поиск в прямоугольнике
```json
POST /organizations/in-rectangle
{
  "lat_min": 55.7,
  "lat_max": 55.9,
  "lon_min": 37.5,
  "lon_max": 37.7
}
```

### Создать организацию
```json
POST /organizations/
{
  "name": "ООО Пример",
  "building_id": 1,
  "phone_numbers": ["1-111-111", "2-222-222"],
  "activity_ids": [1, 3]
}
```

---

## Что такое Alembic и зачем он нужен?

**Alembic** — это система версионирования схемы базы данных.

**Проблема без Alembic:** ты изменил модель Python (добавил столбец),
но БД об этом не знает. Нужно руками писать SQL `ALTER TABLE`.

**Решение с Alembic:**
```bash
# Создать миграцию автоматически (Alembic сравнит модели с БД)
alembic revision --autogenerate -m "добавил поле email в organizations"

# Применить миграцию
alembic upgrade head

# Откатить последнюю миграцию
alembic downgrade -1
```

Каждая миграция — это файл в `alembic/versions/` с функциями `upgrade()` и `downgrade()`.
