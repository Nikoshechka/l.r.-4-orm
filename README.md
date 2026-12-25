# Лабораторные работы 4–5. ORM и REST API

Предметная область взята из курсовой: раздел генерации протоколов собраний в AlwaCRM.
В проекте описаны карточка собрания, аудиозапись, расшифровка, протокол и поручения.

Стек: Python, FastAPI, SQLAlchemy, Alembic, SQLite.

Слои:
- `app/controllers` — HTTP-ручки
- `app/schemas` — входные и выходные схемы Pydantic
- `app/services` — бизнес-логика и commit
- `app/repositories` — запросы к базе
- `app/models` — ORM-модели

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Миграции

```bash
alembic upgrade head
alembic revision --autogenerate -m "описание"
alembic downgrade -1
```

## Запуск API

```bash
uvicorn app.main:app --reload --port 8000
```

Документация: http://127.0.0.1:8000/docs

Основные запросы:
- `GET /meetings/`
- `POST /meetings/`
- `GET /meetings/{id}`
- `PUT /meetings/{id}`
- `PATCH /meetings/{id}`
- `DELETE /meetings/{id}`
- `POST /meetings/{id}/protocol`
- `POST /meetings/{id}/protocol/approve`
- `POST /meetings/{id}/protocol/reject`
- `POST /meetings/{id}/assignments`

## Проверка репозитория

```bash
python -m examples.check_meetings
```

## Схема данных

Карточка собрания — центральная сущность. К ней привязаны файл диктофона, распознанный текст, черновик протокола и список поручений.
