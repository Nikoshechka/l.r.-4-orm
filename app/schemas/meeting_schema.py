from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class AudioFileResponse(BaseModel):
    id: int
    path: str
    duration_sec: int
    meeting_id: int

    model_config = ConfigDict(from_attributes=True)


class TranscriptResponse(BaseModel):
    id: int
    text: str
    meeting_id: int

    model_config = ConfigDict(from_attributes=True)


class ProtocolResponse(BaseModel):
    id: int
    meeting_id: int
    draft_text: str
    status: str
    approved_at: datetime | None = None
    pdf_path: str | None = None

    model_config = ConfigDict(from_attributes=True)


class AssignmentResponse(BaseModel):
    id: int
    meeting_id: int
    protocol_id: int | None = None
    text: str
    responsible: str
    due_date: date | None = None

    model_config = ConfigDict(from_attributes=True)


class MeetingBase(BaseModel):
    topic: str = Field(min_length=1, max_length=200)
    starts_at: datetime
    agenda: str = ""
    participants: str = ""


class MeetingCreate(MeetingBase):
    status: str = Field(default="planned", max_length=30)


class MeetingUpdate(MeetingBase):
    status: str = Field(max_length=30)


class MeetingPatch(BaseModel):
    topic: str | None = Field(default=None, min_length=1, max_length=200)
    starts_at: datetime | None = None
    agenda: str | None = None
    participants: str | None = None
    status: str | None = Field(default=None, max_length=30)


class MeetingResponse(MeetingBase):
    id: int
    status: str

    model_config = ConfigDict(from_attributes=True)


class MeetingDetailsResponse(MeetingResponse):
    audio_file: AudioFileResponse | None = None
    transcript: TranscriptResponse | None = None
    protocol: ProtocolResponse | None = None
    assignments: list[AssignmentResponse] = Field(default_factory=list)


class ProtocolDraft(BaseModel):
    draft_text: str = Field(min_length=1)


class ProtocolDecision(BaseModel):
    comment: str | None = None


class AssignmentCreate(BaseModel):
    text: str = Field(min_length=1)
    responsible: str = Field(min_length=1, max_length=120)
    due_date: date | None = None
