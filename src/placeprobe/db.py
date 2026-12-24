"""SQLite persistence for analysis results."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import DateTime, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    status: Mapped[str] = mapped_column(String(16), default="pending")
    hint: Mapped[str | None] = mapped_column(Text, nullable=True)
    model: Mapped[str | None] = mapped_column(String(128), nullable=True)
    result_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    @property
    def result(self) -> dict[str, Any] | None:
        return json.loads(self.result_json) if self.result_json else None

    @property
    def has_image(self) -> bool:
        return self.image_deleted_at is None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() + "Z",
            "status": self.status,
            "hint": self.hint,
            "model": self.model,
            "image_available": self.has_image,
            "result": self.result,
            "error": self.error,
        }


class Database:
    def __init__(self, url: str):
        self.engine = create_engine(url, connect_args={"check_same_thread": False})
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(self.engine, expire_on_commit=False)

    def session(self) -> Session:
        return self.Session()

    def get(self, analysis_id: str) -> Analysis | None:
        with self.session() as s:
            return s.get(Analysis, analysis_id)

    def recent(self, limit: int = 50, offset: int = 0) -> list[Analysis]:
        # SQLite offsets are signed 64-bit integers.
        offset = max(0, min(offset, 2**63 - 1))
        with self.session() as s:
            stmt = (
                select(Analysis)
                .order_by(Analysis.created_at.desc(), Analysis.id.desc())
                .limit(limit)
                .offset(offset)
            )
            return list(s.scalars(stmt))
