from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.meeting import Meeting


class MeetingRepository:
    """Репозиторий карточек собраний.

    commit() здесь не вызывается: сохранение делает вызывающий код,
    чтобы несколько действий можно было собрать в одну транзакцию.
    """

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, meeting_id: int) -> Meeting | None:
        return self.session.get(Meeting, meeting_id)

    def get_by_id_with_details(self, meeting_id: int) -> Meeting | None:
        stmt = (
            select(Meeting)
            .where(Meeting.id == meeting_id)
            .options(
                selectinload(Meeting.audio_file),
                selectinload(Meeting.transcript),
                selectinload(Meeting.protocol),
                selectinload(Meeting.assignments),
            )
        )
        return self.session.scalars(stmt).one_or_none()

    def get_by_topic(self, topic: str) -> Meeting | None:
        stmt = select(Meeting).where(Meeting.topic == topic)
        return self.session.scalars(stmt).one_or_none()

    def get_all(self) -> list[Meeting]:
        stmt = select(Meeting).order_by(Meeting.starts_at)
        return list(self.session.scalars(stmt))

    def get_all_with_details(self) -> list[Meeting]:
        # selectinload нужен, чтобы не ловить N+1 при чтении связей
        stmt = (
            select(Meeting)
            .options(
                selectinload(Meeting.audio_file),
                selectinload(Meeting.transcript),
                selectinload(Meeting.protocol),
                selectinload(Meeting.assignments),
            )
            .order_by(Meeting.starts_at)
        )
        return list(self.session.scalars(stmt))

    def add(self, meeting: Meeting) -> None:
        self.session.add(meeting)

    def update_status(self, meeting: Meeting, status: str) -> Meeting:
        meeting.status = status
        return meeting

    def delete(self, meeting: Meeting) -> None:
        self.session.delete(meeting)
