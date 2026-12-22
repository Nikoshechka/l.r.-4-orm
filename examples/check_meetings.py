"""Проверка CRUD репозитория собраний на локальной SQLite."""

from datetime import date, datetime

from sqlalchemy.orm import Session

from app.db.engine import engine
from app.models.assignment import Assignment
from app.models.audio_file import AudioFile
from app.models.meeting import Meeting
from app.models.protocol import Protocol
from app.models.transcript import Transcript
from app.repositories.meeting_repository import MeetingRepository


def main() -> None:
    with Session(engine) as session, session.begin():
        repo = MeetingRepository(session)

        meeting = Meeting(
            topic="Планёрка коммерческого блока",
            starts_at=datetime(2026, 12, 15, 10, 0),
            agenda="Ассортимент, поставки, остатки на складе",
            participants="председатель, секретарь, менеджеры направлений",
            status="recorded",
        )
        meeting.audio_file = AudioFile(
            path="storage/audio/planerka-2026-12-15.wav",
            duration_sec=2460,
        )
        meeting.transcript = Transcript(
            text="Обсудили остатки сковород и срок поставки крышек.",
        )
        meeting.protocol = Protocol(
            draft_text="Решили уточнить срок поставки крышек до пятницы.",
            status="draft",
        )
        repo.add(meeting)
        session.flush()

        meeting.assignments.append(
            Assignment(
                protocol=meeting.protocol,
                text="Запросить у снабжения дату поставки крышек",
                responsible="секретарь",
                due_date=date(2026, 12, 18),
            )
        )

    with Session(engine) as session:
        repo = MeetingRepository(session)
        found = repo.get_by_topic("Планёрка коммерческого блока")
        if found is None:
            raise SystemExit("Собрание не найдено")

        print("Создано собрание:", found.id, found.topic, found.status)
        detailed = repo.get_all_with_details()
        for item in detailed:
            protocol_status = item.protocol.status if item.protocol else "-"
            print(
                f"- {item.topic}: протокол={protocol_status}, "
                f"поручений={len(item.assignments)}"
            )

    with Session(engine) as session, session.begin():
        repo = MeetingRepository(session)
        found = repo.get_by_topic("Планёрка коммерческого блока")
        if found is not None:
            repo.update_status(found, "approved")
            print("Статус обновлён:", found.status)

    with Session(engine) as session, session.begin():
        repo = MeetingRepository(session)
        found = repo.get_by_topic("Планёрка коммерческого блока")
        if found is not None:
            repo.delete(found)
            print("Тестовая запись удалена")


if __name__ == "__main__":
    main()
