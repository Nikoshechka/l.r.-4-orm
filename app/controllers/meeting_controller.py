from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_meeting_service
from app.schemas.meeting_schema import (
    AssignmentCreate,
    MeetingCreate,
    MeetingDetailsResponse,
    MeetingPatch,
    MeetingResponse,
    MeetingUpdate,
    ProtocolDraft,
)
from app.services.meeting_service import MeetingService

router = APIRouter(prefix="/meetings", tags=["meetings"])


@router.get("/", response_model=list[MeetingDetailsResponse])
def list_meetings(
    with_details: bool = Query(default=True, description="Подгрузить протокол и поручения"),
    service: MeetingService = Depends(get_meeting_service),
):
    return service.list_meetings(with_details=with_details)


@router.get("/{meeting_id}", response_model=MeetingDetailsResponse)
def get_meeting(
    meeting_id: int,
    service: MeetingService = Depends(get_meeting_service),
):
    return service.get_meeting(meeting_id, with_details=True)


@router.post("/", response_model=MeetingResponse, status_code=status.HTTP_201_CREATED)
def create_meeting(
    payload: MeetingCreate,
    service: MeetingService = Depends(get_meeting_service),
):
    return service.create_meeting(payload)


@router.put("/{meeting_id}", response_model=MeetingResponse)
def update_meeting(
    meeting_id: int,
    payload: MeetingUpdate,
    service: MeetingService = Depends(get_meeting_service),
):
    return service.update_meeting(meeting_id, payload)


@router.patch("/{meeting_id}", response_model=MeetingResponse)
def patch_meeting(
    meeting_id: int,
    payload: MeetingPatch,
    service: MeetingService = Depends(get_meeting_service),
):
    return service.patch_meeting(meeting_id, payload)


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_meeting(
    meeting_id: int,
    service: MeetingService = Depends(get_meeting_service),
) -> None:
    service.delete_meeting(meeting_id)


@router.post("/{meeting_id}/protocol", response_model=MeetingDetailsResponse)
def save_protocol(
    meeting_id: int,
    payload: ProtocolDraft,
    service: MeetingService = Depends(get_meeting_service),
):
    return service.save_protocol_draft(meeting_id, payload)


@router.post("/{meeting_id}/protocol/approve", response_model=MeetingDetailsResponse)
def approve_protocol(
    meeting_id: int,
    service: MeetingService = Depends(get_meeting_service),
):
    return service.approve_protocol(meeting_id)


@router.post("/{meeting_id}/protocol/reject", response_model=MeetingDetailsResponse)
def reject_protocol(
    meeting_id: int,
    service: MeetingService = Depends(get_meeting_service),
):
    return service.reject_protocol(meeting_id)


@router.post("/{meeting_id}/assignments", response_model=MeetingDetailsResponse)
def add_assignment(
    meeting_id: int,
    payload: AssignmentCreate,
    service: MeetingService = Depends(get_meeting_service),
):
    return service.add_assignment(meeting_id, payload)
