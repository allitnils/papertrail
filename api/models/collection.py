import uuid
from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from api.db.base import Base


class Collection(Base):
    __tablename__ = "collections"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    color: Mapped[str] = mapped_column(String(16), default="#6366f1")
    description: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    paper_collections: Mapped[list["PaperCollection"]] = relationship(
        "PaperCollection", back_populates="collection", cascade="all, delete-orphan"
    )


class PaperCollection(Base):
    __tablename__ = "paper_collections"
    __table_args__ = (UniqueConstraint("paper_id", "collection_id"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    paper_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), index=True)
    collection_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("collections.id", ondelete="CASCADE"), index=True)

    paper: Mapped["Paper"] = relationship("Paper", back_populates="paper_collections")  # noqa: F821
    collection: Mapped[Collection] = relationship("Collection", back_populates="paper_collections")
