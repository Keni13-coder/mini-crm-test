# Mini CRM - Lead Distribution System

Система автоматического распределения лидов между операторами на основе весов и лимитов нагрузки.

## Архитектура

### Схема данных

#### Основные сущности:

1. **Operator** - Оператор
   - `id` - уникальный идентификатор
   - `name` - имя оператора
   - `active` - активность (boolean)
   - `load_limit` - лимит нагрузки (количество активных обращений)

2. **Source** - Источник (бот)
   - `id` - уникальный идентификатор
   - `name` - название источника
   - `code` - уникальный код источника

3. **Lead** - Лид
   - `id` - внутренний идентификатор
   - `external_id` - внешний уникальный идентификатор
   - `email`, `phone`, `name` - контактные данные

4. **Contact** - Обращение
   - `id` - уникальный идентификатор
   - `lead_id` - ссылка на лида
   - `source_id` - ссылка на источник
   - `operator_id` - ссылка на оператора (может быть NULL)
   - `is_active` - активность обращения
   - `message` - текст обращения

5. **OperatorSource** - Связь оператора с источником
   - `operator_id` - ссылка на оператора
   - `source_id` - ссылка на источник
   - `weight` - вес оператора для данного источника

### Логика распределения

#### Принадлежность обращения к лиду
Лиды идентифицируются по `external_id`. При создании обращения:
1. Система ищет существующего лида по `external_id`
2. Если лид не найден, создается новый
3. Обращение привязывается к найденному/созданному лиду

#### Учет весов
Для каждого источника операторы имеют веса в таблице `OperatorSource`:
1. При создании обращения система получает всех операторов для данного источника
2. Фильтрует только активных операторов (`active = True`)
3. Проверяет лимиты нагрузки (текущие активные обращения < `load_limit`)
4. Использует weighted random choice на основе весов операторов

#### Учет лимитов нагрузки
Текущая нагрузка оператора = количество активных обращений (`is_active = True`):
1. Перед распределением проверяется: `current_load < load_limit`
2. Операторы с превышенным лимитом исключаются из распределения
3. Дополнительная проверка после выбора (защита от race conditions)

#### Отсутствие операторов
Если нет доступных операторов:
1. Обращение создается с `operator_id = NULL`
2. Такие обращения можно обработать позже при освобождении операторов

## API Endpoints

### Операторы
- `POST /api/operators/` - создать оператора
- `GET /api/operators/` - список операторов
- `GET /api/operators/{id}` - получить оператора
- `PUT /api/operators/{id}` - обновить оператора

### Источники
- `POST /api/sources/` - создать источник
- `GET /api/sources/` - список источников
- `POST /api/sources/{id}/operators` - назначить операторов источнику
- `GET /api/sources/{id}/operators` - получить операторов источника

### Обращения
- `POST /api/contacts/` - создать обращение (с автораспределением)
- `GET /api/contacts/` - список обращений
- `GET /api/contacts/{id}` - получить обращение

### Лиды
- `GET /api/leads/` - список лидов
- `GET /api/leads/{id}` - получить лида
- `GET /api/leads/external/{external_id}` - получить лида по external_id

### Статистика
- `GET /api/contacts/statistics/operators` - статистика по операторам
- `GET /api/contacts/statistics/sources` - статистика по источникам

## Установка и запуск

1. Установить зависимости:
```bash
pip install -r requirements.txt
```

2. Запустить сервер:
```bash
uvicorn app.main:app --reload
```

3. Открыть документацию API:
```
http://localhost:8000/docs
```

## Пример использования

### 1. Создать оператора
```bash
curl -X POST "http://localhost:8000/api/operators/" \
  -H "Content-Type: application/json" \
  -d '{"name": "Иван Иванов", "active": true, "load_limit": 5}'
```

### 2. Создать источник
```bash
curl -X POST "http://localhost:8000/api/sources/" \
  -H "Content-Type: application/json" \
  -d '{"name": "Telegram Bot", "code": "tg_bot"}'
```

### 3. Назначить оператора источнику
```bash
curl -X POST "http://localhost:8000/api/sources/1/operators" \
  -H "Content-Type: application/json" \
  -d '{"operators": [{"operator_id": 1, "weight": 1.0}]}'
```

### 4. Создать обращение
```bash
curl -X POST "http://localhost:8000/api/contacts/" \
  -H "Content-Type: application/json" \
  -d '{"lead_external_id": "user123", "source_id": 1, "message": "Нужна помощь"}'
```

## Тестирование

### Основные тесты
```bash
python3 test_api.py
```

### Тесты граничных случаев
```bash
python3 test_edge_cases.py
```

## Docker

### Сборка и запуск
```bash
docker-compose up --build
```

### Только запуск
```bash
docker-compose up
```

## Структура проекта

```
mini-crm-test/
├── app/
│   ├── __init__.py
│   ├── main.py              # Точка входа FastAPI
│   ├── db.py                # Конфигурация БД
│   ├── models.py            # SQLAlchemy модели
│   ├── schemas.py           # Pydantic схемы
│   ├── services/            # Бизнес-логика
│   │   ├── distribution.py  # Логика распределения
│   │   ├── operators.py     # Сервис операторов
│   │   ├── leads.py         # Сервис лидов
│   │   └── contacts.py      # Сервис обращений
│   ├── routers/             # API роуты
│   │   ├── operators.py
│   │   ├── sources.py
│   │   ├── contacts.py
│   │   └── leads.py
│   └── utils/
│       └── load_count.py    # Утилиты подсчета нагрузки
├── test_api.py              # Основные тесты
├── test_edge_cases.py       # Тесты граничных случаев
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Технические детали

- **Python 3.12** + **FastAPI**
- **SQLAlchemy 2.0** (async) + **SQLite**
- **Pydantic v2** для валидации
- Чистая архитектура с разделением на слои (models, schemas, services, routers)
- Автоматическое создание БД при старте приложения
- Weighted random distribution для справедливого распределения
- Защита от race conditions при проверке лимитов