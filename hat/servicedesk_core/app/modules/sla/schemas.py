from datetime import datetime
from pydantic import BaseModel, ConfigDict

class SLAResponse(BaseModel):
    id: int
    ticket_id: int
    deadline_at: datetime
    is_breached: bool

    model_config = ConfigDict(from_attributes=True)
