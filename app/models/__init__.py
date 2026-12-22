# Импорт всех моделей нужен, чтобы Alembic увидел таблицы при autogenerate.
from app.models.assignment import Assignment
from app.models.audio_file import AudioFile
from app.models.meeting import Meeting
from app.models.protocol import Protocol
from app.models.transcript import Transcript

__all__ = ["Meeting", "AudioFile", "Transcript", "Protocol", "Assignment"]
