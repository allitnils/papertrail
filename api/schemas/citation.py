import uuid
from pydantic import BaseModel


class CitationRead(BaseModel):
    id: uuid.UUID
    citing_id: uuid.UUID
    cited_id: uuid.UUID

    model_config = {"from_attributes": True}
