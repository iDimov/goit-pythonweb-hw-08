# Тема 8. REST API для контактів

REST API для зберігання та управління контактами на **FastAPI + SQLAlchemy + PostgreSQL**.

## Можливості

- CRUD контактів (ім'я, прізвище, email, телефон, день народження, додаткова інформація)
- Пошук за іменем, прізвищем, email через query-параметри (`?first_name=...`)
- Ендпоінт `/contacts/birthdays` — контакти з днями народження у найближчі 7 днів (налаштовується параметром `days`)
- Swagger UI на `/docs`, ReDoc на `/redoc`
- Pydantic v2 для валідації вхідних даних
- Alembic для міграцій схеми БД

## Структура

```
hw08-contacts/
├── app/
│   ├── main.py            # FastAPI-застосунок
│   ├── config.py          # DATABASE_URL з .env
│   ├── database.py        # engine, SessionLocal, Base, get_db
│   ├── models.py          # SQLAlchemy-модель Contact
│   ├── schemas.py         # Pydantic-схеми
│   ├── crud.py            # операції з БД
│   └── routes/contacts.py # ендпоінти /contacts
├── alembic/               # міграції
├── alembic.ini
├── docker-compose.yml     # PostgreSQL 16
├── requirements.txt
└── .env.example
```

## Швидкий старт

### 1. PostgreSQL через Docker

```bash
cd hw08-contacts
docker compose up -d
```

(Або використати власний Postgres — тоді підправте `DATABASE_URL` у `.env`.)

### 2. Віртуальне середовище та залежності

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Змінні оточення

```bash
cp .env.example .env
```

Значення за замовчуванням підходять для `docker-compose.yml` з цього репо.

### 4. Міграції

```bash
alembic upgrade head
```

### 5. Запуск сервера

```bash
uvicorn app.main:app --reload
```

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

## Ендпоінти

| Метод  | Шлях                           | Опис                                                                   |
| ------ | ------------------------------ | ---------------------------------------------------------------------- |
| POST   | `/contacts/`                   | Створити контакт                                                       |
| GET    | `/contacts/`                   | Список усіх контактів (+ пошук `first_name`, `last_name`, `email`)     |
| GET    | `/contacts/birthdays?days=7`   | Контакти з днями народження у найближчі `N` днів (за замовчуванням 7)  |
| GET    | `/contacts/{id}`               | Один контакт за ID                                                     |
| PUT    | `/contacts/{id}`               | Оновити контакт                                                        |
| DELETE | `/contacts/{id}`               | Видалити контакт                                                       |

### Приклади запитів

Створення контакту:

```bash
curl -X POST http://127.0.0.1:8000/contacts/ \
  -H "Content-Type: application/json" \
  -d '{
        "first_name": "Ivan",
        "last_name": "Petrenko",
        "email": "ivan@example.com",
        "phone": "+380501112233",
        "birthday": "1990-05-12",
        "extra_info": "Колега з Kyiv"
      }'
```

Пошук за прізвищем:

```bash
curl "http://127.0.0.1:8000/contacts/?last_name=petrenko"
```

Дні народження у найближчі 7 днів:

```bash
curl "http://127.0.0.1:8000/contacts/birthdays"
```

## Створення нових міграцій

Після зміни `app/models.py`:

```bash
alembic revision --autogenerate -m "your message"
alembic upgrade head
```
