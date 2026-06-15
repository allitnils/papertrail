import uuid
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from api.db.base import Base


class Citation(Base):
    __tablename__ = "citations"
    __table_args__ = (UniqueConstraint("citing_id", "cited_id"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    citing_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), index=True)
    cited_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), index=True)

    citing_paper: Mapped["Paper"] = relationship(  # noqa: F821
        "Paper", foreign_keys=[citing_id], back_populates="citing"
    )
    cited_paper: Mapped["Paper"] = relationship(  # noqa: F821
        "Paper", foreign_keys=[cited_id], back_populates="cited_by"
    )
