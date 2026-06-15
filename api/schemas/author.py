import uuid
from pydantic import BaseModel


class AuthorBase(BaseModel):
    name: str
    orcid: str | None = None
    affiliation: str | None = None


class AuthorCreate(AuthorBase):
    pass


class AuthorRead(AuthorBase):
    id: uuid.UUID

    model_config = {"from_attributes": True}
