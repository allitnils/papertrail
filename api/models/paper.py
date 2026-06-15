import uuid
from datetime import datetime
from sqlalchemy import String, Text, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector
from api.db.base import Base


class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    doi: Mapped[str | None] = mapped_column(String(255), unique=True, index=True, nullable=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    abstract: Mapped[str | None] = mapped_column(Text, nullable=True)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    venue: Mapped[str | None] = mapped_column(String(512), nullable=True)
    url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    pdf_path: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)
    citation_count: Mapped[int] = mapped_column(Integer, default=0)
    reference_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    paper_authors: Mapped[list["PaperAuthor"]] = relationship(  # noqa: F821
        "PaperAuthor", back_populates="paper", cascade="all, delete-orphan"
    )
    citing: Mapped[list["Citation"]] = relationship(  # noqa: F821
        "Citation", foreign_keys="Citation.citing_id", back_populates="citing_paper"
    )
    cited_by: Mapped[list["Citation"]] = relationship(  # noqa: F821
        "Citation", foreign_keys="Citation.cited_id", back_populates="cited_paper"
    )
    paper_collections: Mapped[list["PaperCollection"]] = relationship(  # noqa: F821
        "PaperCollection", back_populates="paper", cascade="all, delete-orphan"
    )
