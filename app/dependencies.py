from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.repositories.meeting_repository import MeetingRepository
from app.services.meeting_service import MeetingService


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_meeting_repository(
    session: Session = Depends(get_session),
) -> MeetingRepository:
    return MeetingRepository(session)


def get_meeting_service(
    repo: MeetingRepository = Depends(get_meeting_repository),
) -> MeetingService:
    return MeetingService(repo)
