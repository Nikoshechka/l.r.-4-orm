from datetime import datetime

from sqlalchemy.exc import IntegrityError

from app.models.assignment import Assignment
from app.models.meeting import Meeting
from app.models.protocol import Protocol
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.meeting_schema import (
    AssignmentCreate,
    MeetingCreate,
    MeetingPatch,
    MeetingUpdate,
    ProtocolDraft,
)


class MeetingNotFoundError(Exception):
    def __init__(self, meeting_id: int) -> None:
        self.meeting_id = meeting_id
        super().__init__(f"Meeting {meeting_id} not found")


class ProtocolValidationError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ProtocolConflictError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class MeetingService:
    """Бизнес-логика карточек собраний и протоколов.

    Репозиторий только читает и пишет данные. Сервис проверяет правила,
    собирает связанные объекты и делает commit на одну операцию.
    """

    allowed_statuses = {"planned", "recorded", "drafted", "approved", "rejected"}

    def __init__(self, repo: MeetingRepository) -> None:
        self.repo = repo

    def list_meetings(self, with_details: bool = False) -> list[Meeting]:
        if with_details:
            return self.repo.get_all_with_details()
        return self.repo.get_all()

    def get_meeting(self, meeting_id: int, with_details: bool = False) -> Meeting:
        meeting = (
            self.repo.get_by_id_with_details(meeting_id)
            if with_details
            else self.repo.get_by_id(meeting_id)
        )
        if meeting is None:
            raise MeetingNotFoundError(meeting_id)
        return meeting

    def create_meeting(self, data: MeetingCreate) -> Meeting:
        self._check_status(data.status)
        meeting = Meeting(
            topic=data.topic,
            starts_at=data.starts_at,
            agenda=data.agenda,
            participants=data.participants,
            status=data.status,
        )
        self.repo.add(meeting)
        self._commit()
        self.repo.session.refresh(meeting)
        return meeting

    def update_meeting(self, meeting_id: int, data: MeetingUpdate) -> Meeting:
        meeting = self.get_meeting(meeting_id)
        self._check_status(data.status)
        meeting.topic = data.topic
        meeting.starts_at = data.starts_at
        meeting.agenda = data.agenda
        meeting.participants = data.participants
        meeting.status = data.status
        self._commit()
        self.repo.session.refresh(meeting)
        return meeting

    def patch_meeting(self, meeting_id: int, data: MeetingPatch) -> Meeting:
        meeting = self.get_meeting(meeting_id)
        if data.topic is not None:
            meeting.topic = data.topic
        if data.starts_at is not None:
            meeting.starts_at = data.starts_at
        if data.agenda is not None:
            meeting.agenda = data.agenda
        if data.participants is not None:
            meeting.participants = data.participants
        if data.status is not None:
            self._check_status(data.status)
            meeting.status = data.status
        self._commit()
        self.repo.session.refresh(meeting)
        return meeting

    def delete_meeting(self, meeting_id: int) -> None:
        meeting = self.get_meeting(meeting_id, with_details=True)
        self.repo.delete(meeting)
        self._commit()

    def save_protocol_draft(self, meeting_id: int, data: ProtocolDraft) -> Meeting:
        meeting = self.get_meeting(meeting_id, with_details=True)
        if meeting.protocol is None:
            meeting.protocol = Protocol(draft_text=data.draft_text, status="draft")
        else:
            if meeting.protocol.status == "approved":
                raise ProtocolConflictError("Утверждённый протокол нельзя переписать")
            meeting.protocol.draft_text = data.draft_text
            meeting.protocol.status = "draft"
            meeting.protocol.approved_at = None
        meeting.status = "drafted"
        self._commit()
        return self.get_meeting(meeting_id, with_details=True)

    def approve_protocol(self, meeting_id: int) -> Meeting:
        meeting = self.get_meeting(meeting_id, with_details=True)
        protocol = meeting.protocol
        if protocol is None or not protocol.draft_text.strip():
            raise ProtocolValidationError("Сначала нужно сохранить черновик протокола")
        if protocol.status == "approved":
            raise ProtocolConflictError("Протокол уже утверждён")
        protocol.status = "approved"
        protocol.approved_at = datetime.now()
        meeting.status = "approved"
        self._commit()
        return self.get_meeting(meeting_id, with_details=True)

    def reject_protocol(self, meeting_id: int) -> Meeting:
        meeting = self.get_meeting(meeting_id, with_details=True)
        protocol = meeting.protocol
        if protocol is None:
            raise ProtocolValidationError("У собрания ещё нет протокола")
        if protocol.status == "approved":
            raise ProtocolConflictError("Утверждённый протокол нельзя отклонить")
        protocol.status = "rejected"
        protocol.approved_at = None
        meeting.status = "rejected"
        self._commit()
        return self.get_meeting(meeting_id, with_details=True)

    def add_assignment(self, meeting_id: int, data: AssignmentCreate) -> Meeting:
        meeting = self.get_meeting(meeting_id, with_details=True)
        assignment = Assignment(
            text=data.text,
            responsible=data.responsible,
            due_date=data.due_date,
            protocol=meeting.protocol,
        )
        meeting.assignments.append(assignment)
        self._commit()
        return self.get_meeting(meeting_id, with_details=True)

    def _check_status(self, status: str) -> None:
        if status not in self.allowed_statuses:
            raise ProtocolValidationError(
                "Статус должен быть одним из: planned, recorded, drafted, approved, rejected"
            )

    def _commit(self) -> None:
        try:
            self.repo.session.commit()
        except IntegrityError:
            self.repo.session.rollback()
            raise
