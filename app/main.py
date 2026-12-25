from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.controllers import meeting_controller
from app.services.meeting_service import (
    MeetingNotFoundError,
    ProtocolConflictError,
    ProtocolValidationError,
)

app = FastAPI(title="Сервис протоколов собраний")
app.include_router(meeting_controller.router)


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "protocol-api", "docs": "/docs"}


@app.exception_handler(MeetingNotFoundError)
async def meeting_not_found_handler(request: Request, exc: MeetingNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": f"Собрание {exc.meeting_id} не найдено"},
    )


@app.exception_handler(ProtocolValidationError)
async def protocol_validation_handler(request: Request, exc: ProtocolValidationError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.message},
    )


@app.exception_handler(ProtocolConflictError)
async def protocol_conflict_handler(request: Request, exc: ProtocolConflictError):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message},
    )
