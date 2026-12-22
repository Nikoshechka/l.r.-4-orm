# Лабораторная работа 4. ORM, репозиторий и миграции

Предметная область взята из курсовой: раздел генерации протоколов собраний в AlwaCRM.
В проекте описаны карточка собрания, аудиозапись, расшифровка, протокол и поручения.

Стек: Python, SQLAlchemy, Alembic, SQLite.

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

## Проверка репозитория

```bash
python -m examples.check_meetings
```

Скрипт создаёт собрание, читает его вместе с протоколом и поручениями, обновляет статус и удаляет запись.

## Схема данных

Карточка собрания — центральная сущность. К ней привязаны файл диктофона, распознанный текст, черновик протокола и список поручений.

```mermaid
erDiagram
    MEETING ||--o| AUDIO_FILE : has
    MEETING ||--o| TRANSCRIPT : has
    MEETING ||--o| PROTOCOL : has
    MEETING ||--o{ ASSIGNMENT : contains
    PROTOCOL ||--o{ ASSIGNMENT : fixes

    MEETING {
        int id
        string topic
        datetime starts_at
        string agenda
        string participants
        string status
    }
    AUDIO_FILE {
        int id
        int meeting_id
        string path
        int duration_sec
    }
    TRANSCRIPT {
        int id
        int meeting_id
        string text
    }
    PROTOCOL {
        int id
        int meeting_id
        string draft_text
        datetime approved_at
        string pdf_path
        string status
    }
    ASSIGNMENT {
        int id
        int meeting_id
        int protocol_id
        string text
        string responsible
        date due_date
    }
```
