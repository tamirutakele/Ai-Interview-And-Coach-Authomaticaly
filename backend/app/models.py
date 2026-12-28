from datetime import datetime

from sqlalchemy import JSON, LargeBinary, String, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Interview(Base):
    __tablename__ = "interviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    candidate_id: Mapped[int]
    field: Mapped[str] = mapped_column(String(100))
    questions: Mapped[list] = mapped_column(JSON)
    answers: Mapped[list] = mapped_column(JSON)
    photo: Mapped[bytes | None] = mapped_column(LargeBinary)
    score: Mapped[int | None]
    feedback: Mapped[str | None]
