from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models here so Alembic can detect them
from api.models.paper import Paper  # noqa: F401, E402
from api.models.author import Author, PaperAuthor  # noqa: F401, E402
from api.models.citation import Citation  # noqa: F401, E402
from api.models.collection import Collection, PaperCollection  # noqa: F401, E402
