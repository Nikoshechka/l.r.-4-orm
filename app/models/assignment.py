from datetime import date

from sqlalchemy import Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(primary_key=True)
    meeting_id: Mapped[int] = mapped_column(ForeignKey("meetings.id"))
    protocol_id: Mapped[int | None] = mapped_column(ForeignKey("protocols.id"), nullable=True)
    text: Mapped[str] = mapped_column(Text)
    responsible: Mapped[str] = mapped_column(String(120))
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    meeting: Mapped["Meeting"] = relationship(back_populates="assignments")
    protocol: Mapped["Protocol | None"] = relationship(back_populates="assignments")

    def __repr__(self) -> str:
        return f"<Assignment id={self.id} responsible={self.responsible!r}>"
